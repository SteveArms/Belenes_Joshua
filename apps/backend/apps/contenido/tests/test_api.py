from django.test import TestCase

from apps.contenido.models import (
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PaginaNosotros,
    PasoProceso,
    UbicacionCifra,
    ValorMarca,
)

RUTA = "/api/contenido/nosotros/"
IMAGEN = {"imagen": "belenes-joshua/nosotros/foto", "texto_alternativo": "Taller"}


class NosotrosApiTests(TestCase):
    def setUp(self):
        PaginaNosotros.objects.create(
            titulo="Nosotros",
            imagen_portada="belenes-joshua/base/hero-pesebre",
            texto_alternativo_portada="Pesebre",
            puntos_llamada_accion="Uno\n\n  Dos ",
        )

    def test_solo_lo_activo_y_en_orden(self):
        for modelo, clave, campo, extra in (
            (ValorMarca, "valores", "titulo", {"descripcion": "x"}),
            (PasoProceso, "pasos", "titulo", {"descripcion": "x"}),
            (MaterialTecnica, "materiales", "titulo", {"descripcion": "x"}),
            (MiembroEquipo, "equipo", "nombre", {"cargo": "x"}),
        ):
            with self.subTest(clave):
                modelo.objects.create(**{campo: "Segundo"}, orden=2, **extra)
                modelo.objects.create(**{campo: "Oculto"}, orden=0, activo=False, **extra)
                modelo.objects.create(**{campo: "Primero"}, orden=1, **extra)
                datos = self.client.get(RUTA).json()[clave]
                self.assertEqual([fila[campo] for fila in datos], ["Primero", "Segundo"])

    def test_las_cifras_se_agrupan_por_ubicacion(self):
        Cifra.objects.create(valor="B", etiqueta="b", orden=2)
        Cifra.objects.create(valor="A", etiqueta="a", orden=1)
        Cifra.objects.create(valor="H", etiqueta="h", ubicacion=UbicacionCifra.HISTORIA)
        Cifra.objects.create(valor="X", etiqueta="x", activo=False)
        cifras = self.client.get(RUTA).json()["cifras"]
        valores = {clave: [c["valor"] for c in lista] for clave, lista in cifras.items()}
        self.assertEqual(valores, {"historia": ["H"], "franja": ["A", "B"], "fundador": []})

    def test_imagenes_optimizadas_o_null(self):
        PasoProceso.objects.create(titulo="Con", descripcion="x", orden=1, **IMAGEN)
        PasoProceso.objects.create(titulo="Sin", descripcion="x", orden=2)
        datos = self.client.get(RUTA).json()
        con, sin = datos["pasos"]
        for imagen in (con["imagen"], datos["pagina"]["imagen_portada"]):
            self.assertIn("f_auto", imagen["url"])
            self.assertIn("q_auto", imagen["url"])
        self.assertEqual(con["imagen"]["texto_alternativo"], "Taller")
        self.assertIsNone(sin["imagen"])

    def test_los_puntos_llegan_como_lista(self):
        pagina = self.client.get(RUTA).json()["pagina"]
        self.assertEqual(pagina["puntos_llamada_accion"], ["Uno", "Dos"])

    def test_consultas_constantes(self):
        for orden in range(5):
            ValorMarca.objects.create(titulo=f"V{orden}", descripcion="x")
        with self.assertNumQueries(6):
            self.client.get(RUTA)

    def test_solo_admite_get(self):
        for metodo in ("post", "put", "patch", "delete"):
            with self.subTest(metodo):
                self.assertEqual(getattr(self.client, metodo)(RUTA).status_code, 405)

    def test_sin_contenido_responde_404(self):
        PaginaNosotros.objects.update(titulo="")
        respuesta = self.client.get(RUTA)
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta.json()["error"], "no_encontrado")
