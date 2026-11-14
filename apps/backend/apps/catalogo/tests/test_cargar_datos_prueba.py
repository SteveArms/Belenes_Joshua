from io import StringIO
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import TestCase

from apps.catalogo import services
from apps.catalogo.models import Categoria, ImagenProducto, Producto
from apps.catalogo.tests.fabricas import crear_categoria, crear_producto

IMAGENES_BASE = [
    {"nombre": "hero-pesebre.png", "public_id": "belenes-joshua/base/hero-pesebre", "url": "u1"},
    {"nombre": "luces.png", "public_id": "belenes-joshua/base/luces", "url": "u2"},
]
COMANDO = "apps.catalogo.management.commands.cargar_datos_prueba"


class CargarDatosPruebaTests(TestCase):
    def setUp(self):
        for objetivo, opciones in (
            (f"{COMANDO}.obtener_imagenes_base", {"return_value": IMAGENES_BASE}),
            ("cloudinary.uploader.upload", {"side_effect": AssertionError("no debe subir")}),
            (
                "cloudinary.uploader.upload_resource",
                {"side_effect": AssertionError("no debe subir")},
            ),
        ):
            parche = mock.patch(objetivo, **opciones)
            parche.start()
            self.addCleanup(parche.stop)

    def cargar(self, *args):
        salida = StringIO()
        call_command("cargar_datos_prueba", *args, stdout=salida)
        return salida.getvalue()

    def test_crea_el_catalogo_de_prueba(self):
        self.cargar()

        self.assertEqual(
            list(Categoria.objects.values_list("nombre", flat=True)),
            ["Pesebres", "Árboles de Navidad", "Luces", "Adornos", "Decoración de mesa"],
        )
        self.assertEqual(Producto.objects.count(), 24)
        self.assertEqual(Producto.objects.filter(es_destacado=True).count(), 8)
        self.assertEqual(Producto.objects.filter(activo=False).count(), 1)
        self.assertTrue(Producto.objects.filter(precio_anterior__isnull=False).exists())

    def test_inactivo_y_fuera_de_temporada_no_son_visibles(self):
        self.cargar()

        visibles = services.listar_productos().total
        self.assertEqual(visibles, 22)
        self.assertIsNone(services.obtener_producto_por_slug("mantel-navideno-descontinuado"))
        self.assertIsNone(services.obtener_producto_por_slug("arbol-edicion-navidad-pasada"))
        self.assertEqual(len(services.obtener_productos_destacados()), 8)

    def test_reutiliza_las_imagenes_base_con_texto_alternativo(self):
        self.cargar()

        usadas = {imagen.imagen.public_id for imagen in ImagenProducto.objects.all()}
        self.assertEqual(usadas, {imagen["public_id"] for imagen in IMAGENES_BASE})
        self.assertEqual(ImagenProducto.objects.filter(es_principal=True).count(), 24)
        imagen = ImagenProducto.objects.get(producto__slug="guirnalda-led-calida-10-m")
        self.assertIn("Guirnalda LED cálida 10 m", imagen.texto_alternativo)
        pesebre = ImagenProducto.objects.get(producto__slug="pesebre-ayacuchano-de-retablo")
        self.assertIn("Sagrada Familia", pesebre.texto_alternativo)
        self.assertFalse(Categoria.objects.filter(imagen="").exists())

    def test_ejecutarlo_dos_veces_no_duplica(self):
        self.cargar()
        self.cargar()

        self.assertEqual(Categoria.objects.count(), 5)
        self.assertEqual(Producto.objects.count(), 24)
        self.assertEqual(ImagenProducto.objects.count(), 24)

    def test_limpiar_solo_borra_los_datos_de_prueba(self):
        self.cargar()
        ajena = crear_categoria(nombre="Regalos")
        propio = crear_producto(Categoria.objects.get(slug="luces"), nombre="Producto real")
        Producto.objects.filter(slug="estrella-luminosa-para-punta").update(precio="1.00")

        salida = self.cargar("--limpiar")

        self.assertIn("Limpieza: 24 productos y 4 categorías", salida)
        self.assertEqual(Producto.objects.count(), 25)
        self.assertTrue(Categoria.objects.filter(pk=ajena.pk).exists())
        self.assertTrue(Producto.objects.filter(pk=propio.pk).exists())
        self.assertEqual(
            str(Producto.objects.get(slug="estrella-luminosa-para-punta").precio), "34.90"
        )

    def test_sin_imagenes_base_avisa_como_subirlas(self):
        with mock.patch(f"{COMANDO}.obtener_imagenes_base", return_value=[]):
            with self.assertRaisesMessage(CommandError, "subir_imagenes_base"):
                self.cargar()
        self.assertFalse(Producto.objects.exists())
