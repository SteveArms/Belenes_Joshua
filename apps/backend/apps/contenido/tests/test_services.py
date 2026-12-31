from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

from apps.auditoria.models import RegistroAuditoria
from apps.contenido import services
from apps.contenido.models import (
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PaginaNosotros,
    PasoProceso,
    ValorMarca,
)

MODELOS = (PaginaNosotros, ValorMarca, PasoProceso, MaterialTecnica, Cifra, MiembroEquipo)


class AuditoriaTests(TestCase):
    def acciones(self):
        return list(RegistroAuditoria.objects.order_by("pk").values_list("accion", flat=True))

    def test_registra_cada_tipo_de_cambio(self):
        valor = services.guardar(ValorMarca(titulo="A", descripcion="x"), 7, "10.0.0.1")
        for campo, dato in (("titulo", "B"), ("activo", False), ("activo", True), ("orden", 3)):
            setattr(valor, campo, dato)
            services.guardar(valor, 7)
        services.guardar(valor, 7)
        services.eliminar(valor, 7)
        self.assertEqual(
            self.acciones(),
            ["crear", "actualizar", "desactivar", "activar", "reordenar", "eliminar"],
        )
        primero = RegistroAuditoria.objects.order_by("pk").first()
        self.assertEqual((primero.modulo, primero.usuario_id), ("contenido", 7))
        self.assertEqual(primero.ip, "10.0.0.1")

    def test_la_imagen_se_guarda_por_su_public_id(self):
        paso = PasoProceso.objects.create(
            titulo="A", descripcion="x", imagen="nosotros/foto", texto_alternativo="Foto"
        )
        paso.refresh_from_db()
        paso.titulo = "B"
        services.guardar(paso)
        registro = RegistroAuditoria.objects.get()
        self.assertEqual(registro.datos_antes["imagen"], "nosotros/foto")
        self.assertEqual(registro.datos_despues["imagen"], "nosotros/foto")


class CargarContenidoTests(TestCase):
    def cargar(self):
        salida = StringIO()
        call_command("cargar_contenido_nosotros", stdout=salida)
        return salida.getvalue()

    def conteos(self):
        return {modelo.__name__: modelo.objects.count() for modelo in MODELOS}

    def test_crea_el_contenido_y_no_duplica(self):
        self.assertIn("Contenido creado", self.cargar())
        antes = self.conteos()
        self.assertEqual(antes["PaginaNosotros"], 1)
        self.assertEqual(antes["PasoProceso"], 4)
        self.assertEqual(antes["MiembroEquipo"], 1)
        self.assertFalse(PasoProceso.objects.filter(imagen="").exists())
        self.assertIn("no se cambió nada", self.cargar())
        self.assertEqual(self.conteos(), antes)

    def test_respeta_lo_ya_editado(self):
        self.cargar()
        PaginaNosotros.objects.update(titulo="Editado")
        ValorMarca.objects.exclude(orden=1).delete()
        self.cargar()
        self.assertEqual(PaginaNosotros.objects.get().titulo, "Editado")
        self.assertEqual(ValorMarca.objects.count(), 1)

    def test_rellena_una_pagina_vacia(self):
        services.obtener_o_crear_pagina()
        self.cargar()
        self.assertTrue(services.obtener_pagina_nosotros().pagina.imagen_portada)

    def test_sin_imagen_base_no_asigna_fotos(self):
        with mock.patch("apps.contenido.services.obtener_imagenes_base", return_value=[]):
            self.cargar()
        self.assertEqual(PaginaNosotros.objects.get().imagen_portada, "")
        self.assertFalse(PasoProceso.objects.exclude(imagen="").exists())
        self.assertEqual(MiembroEquipo.objects.get().texto_alternativo, "")

    @override_settings(FRONTEND_REVALIDACION_URL="http://frontend", REVALIDACION_SECRETO="s")
    def test_espera_a_la_revalidacion(self):
        with (
            mock.patch("apps.core.revalidacion.threading.Thread"),
            mock.patch("apps.core.revalidacion._enviar") as enviar,
            self.captureOnCommitCallbacks(execute=True),
        ):
            self.cargar()
        enviar.assert_called_once_with("http://frontend", "s", ["nosotros"])
