import json
import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

import cloudinary.exceptions
from django.core.management import CommandError, call_command
from django.test import SimpleTestCase, override_settings

from apps.core import services

CREDENCIALES = {"CLOUD_NAME": "nube", "API_KEY": "clave-123", "API_SECRET": "secreto-456"}
URL_BASE = "https://res.cloudinary.com/nube/image/upload/v1/belenes-joshua/base"


def _no_existe(public_id):
    raise cloudinary.exceptions.NotFound(f"Resource not found - {public_id}")


def _subida(ruta, public_id, **opciones):
    return {"secure_url": f"{URL_BASE}/{public_id.rsplit('/', 1)[-1]}.png"}


@override_settings(CLOUDINARY_STORAGE=CREDENCIALES)
class SubirImagenesBaseTests(SimpleTestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name) / "imagenes"
        self.carpeta.mkdir()
        self.registro = Path(temporal.name) / "datos" / "imagenes_base.json"

        self.resource = self._parchear("cloudinary.api.resource", side_effect=_no_existe)
        self.upload = self._parchear("cloudinary.uploader.upload", side_effect=_subida)

    def _parchear(self, objetivo, **opciones):
        parche = mock.patch(objetivo, **opciones)
        self.addCleanup(parche.stop)
        return parche.start()

    def crear(self, nombre, tamano=10):
        ruta = self.carpeta / nombre
        ruta.write_bytes(b"\0" * tamano)
        return ruta

    def ejecutar(self, *argumentos):
        salida = StringIO()
        with mock.patch.object(services, "RUTA_REGISTRO", self.registro):
            call_command("subir_imagenes_base", str(self.carpeta), *argumentos, stdout=salida)
        return salida.getvalue()

    def test_sube_con_public_id_del_nombre_y_sin_sobrescribir(self):
        self.crear("hero-pesebre.png")

        salida = self.ejecutar()

        self.upload.assert_called_once()
        _, opciones = self.upload.call_args
        self.assertEqual(opciones["public_id"], "belenes-joshua/base/hero-pesebre")
        self.assertIs(opciones["overwrite"], False)
        self.assertIn("Subidas: 1, omitidas: 0, fallidas: 0.", salida)
        self.assertEqual(
            json.loads(self.registro.read_text(encoding="utf-8")),
            [
                {
                    "nombre": "hero-pesebre.png",
                    "public_id": "belenes-joshua/base/hero-pesebre",
                    "url": f"{URL_BASE}/hero-pesebre.png",
                }
            ],
        )

    def test_omite_las_que_ya_existen_y_las_registra(self):
        self.crear("hero-pesebre.png")
        self.resource.side_effect = lambda public_id: {"secure_url": f"{URL_BASE}/existente.png"}

        salida = self.ejecutar()

        self.upload.assert_not_called()
        self.assertIn("ya existe en Cloudinary", salida)
        self.assertIn("Subidas: 0, omitidas: 1, fallidas: 0.", salida)
        registro = json.loads(self.registro.read_text(encoding="utf-8"))
        self.assertEqual(registro[0]["url"], f"{URL_BASE}/existente.png")

    def test_rechaza_formatos_no_permitidos_y_archivos_de_mas_de_5_mb(self):
        self.crear("notas.txt")
        self.crear("animacion.gif")
        self.crear("enorme.jpg", tamano=services.TAMANO_MAXIMO + 1)
        self.crear("valida.webp")

        salida = self.ejecutar()

        self.upload.assert_called_once()
        self.assertIn("formato no permitido (.txt)", salida)
        self.assertIn("formato no permitido (.gif)", salida)
        self.assertIn("máximo 5 MB", salida)
        self.assertIn("Subidas: 1, omitidas: 3, fallidas: 0.", salida)

    def test_no_sube_dos_archivos_con_el_mismo_public_id(self):
        self.crear("hero.jpg")
        self.crear("hero.png")

        salida = self.ejecutar()

        self.upload.assert_called_once()
        self.assertIn("ya usa este public_id", salida)

    def test_simular_no_sube_ni_escribe_el_registro(self):
        self.crear("hero-pesebre.png")

        salida = self.ejecutar("--simular")

        self.upload.assert_not_called()
        self.assertFalse(self.registro.exists())
        self.assertIn("Se subiría: hero-pesebre.png", salida)
        self.assertIn("Simulación. Subidas: 1, omitidas: 0, fallidas: 0.", salida)

    def test_cuenta_las_fallidas_sin_mostrar_credenciales(self):
        self.crear("hero-pesebre.png")
        self.upload.side_effect = cloudinary.exceptions.Error("Invalid api_key clave-123")

        with self.assertRaisesMessage(CommandError, "no se pudieron subir"):
            self.ejecutar()

    def test_el_mensaje_de_error_oculta_las_credenciales(self):
        self.crear("hero-pesebre.png")
        self.upload.side_effect = cloudinary.exceptions.Error("Invalid api_key clave-123")

        resultados = services.subir_imagenes_base(self.carpeta)

        self.assertEqual(resultados[0].estado, services.FALLIDA)
        self.assertEqual(resultados[0].detalle, "Invalid api_key ***")

    def test_el_registro_conserva_las_imagenes_anteriores(self):
        self.registro.parent.mkdir()
        anterior = {"nombre": "logo.png", "public_id": "belenes-joshua/base/logo", "url": "u"}
        self.registro.write_text(json.dumps([anterior]), encoding="utf-8")
        self.crear("hero-pesebre.png")

        self.ejecutar()

        public_ids = [i["public_id"] for i in json.loads(self.registro.read_text("utf-8"))]
        self.assertEqual(
            public_ids, ["belenes-joshua/base/hero-pesebre", "belenes-joshua/base/logo"]
        )

    def test_carpeta_inexistente(self):
        with self.assertRaisesMessage(CommandError, "No existe la carpeta"):
            call_command("subir_imagenes_base", str(self.carpeta / "no-existe"), stdout=StringIO())


class ObtenerImagenesBaseTests(SimpleTestCase):
    def test_lee_el_registro(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "imagenes_base.json"
            imagenes = [{"nombre": "a.png", "public_id": "belenes-joshua/base/a", "url": "u"}]
            ruta.write_text(json.dumps(imagenes), encoding="utf-8")
            self.assertEqual(services.obtener_imagenes_base(ruta), imagenes)

    def test_sin_registro_devuelve_una_lista_vacia(self):
        self.assertEqual(services.obtener_imagenes_base(Path("no-existe.json")), [])
