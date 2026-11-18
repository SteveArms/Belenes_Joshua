from decimal import Decimal
from io import BytesIO, StringIO
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import TestCase
from PIL import Image

from apps.catalogo import services
from apps.catalogo.models import Categoria, ImagenProducto, Producto, VarianteProducto
from apps.catalogo.services import FiltrosProductos
from apps.catalogo.tests.fabricas import crear_categoria, crear_producto

IMAGENES_BASE = [
    {"nombre": "hero-pesebre.png", "public_id": "belenes-joshua/base/hero-pesebre", "url": "u1"},
    {"nombre": "luces.png", "public_id": "belenes-joshua/base/luces", "url": "u2"},
]
COMANDO = "apps.catalogo.management.commands.cargar_datos_prueba"
SUBCATEGORIAS = ["Casas para villa", "Árboles", "Palmeras", "Viñedos", "Otros complementos"]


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

    def test_crea_las_categorias_reales(self):
        self.cargar()

        arbol = services.obtener_arbol_categorias()
        self.assertEqual([c.nombre for c in arbol], ["Pesebres", "Complementos"])
        self.assertEqual([c.nombre for c in arbol[1].subcategorias], SUBCATEGORIAS)
        destacadas = {c.nombre for c in services.obtener_categorias(solo_destacadas=True)}
        self.assertEqual(
            destacadas, {"Pesebres", "Casas para villa", "Árboles", "Palmeras", "Viñedos"}
        )

    def test_crea_productos_con_variantes(self):
        self.cargar()

        self.assertEqual(Producto.objects.count(), 22)
        self.assertEqual(Producto.objects.filter(es_destacado=True).count(), 8)
        self.assertEqual(Producto.objects.filter(activo=False).count(), 1)
        self.assertFalse(Producto.objects.filter(variantes__isnull=True).exists())

        casa = Producto.objects.get(slug="casa-colonial-con-balcon")
        self.assertEqual(
            list(casa.variantes.values_list("nombre", "precio", "alto_cm")),
            [
                ("Nro 0", Decimal("39.90"), Decimal("10.0")),
                ("Nro 1", Decimal("59.90"), Decimal("14.0")),
                ("Nro 2", Decimal("89.90"), Decimal("20.0")),
            ],
        )
        for slug in ("vinedo-con-parras", "cerco-de-madera-x10"):
            with self.subTest(slug=slug):
                self.assertEqual(
                    list(
                        Producto.objects.get(slug=slug).variantes.values_list("nombre", flat=True)
                    ),
                    ["Único"],
                )
        self.assertTrue(VarianteProducto.objects.filter(precio_anterior__isnull=False).exists())

    def test_casas_para_villa_crecen_de_precio_con_el_tamano(self):
        self.cargar()

        casas = Producto.objects.filter(categoria__slug="casas-para-villa")
        self.assertEqual(casas.count(), 4)
        for casa in casas:
            with self.subTest(casa=casa.nombre):
                variantes = list(casa.variantes.order_by("orden"))
                self.assertEqual([v.nombre for v in variantes], ["Nro 0", "Nro 1", "Nro 2"])
                precios = [v.precio for v in variantes]
                self.assertEqual(precios, sorted(precios))

    def test_inactivo_y_fuera_de_temporada_no_son_visibles(self):
        self.cargar()

        self.assertEqual(services.listar_productos().total, 20)
        self.assertIsNone(services.obtener_producto_por_slug("establo-descontinuado"))
        self.assertIsNone(services.obtener_producto_por_slug("pesebre-edicion-navidad-pasada"))
        self.assertEqual(len(services.obtener_productos_destacados()), 8)
        complementos = services.listar_productos(FiltrosProductos(categoria="complementos"))
        self.assertEqual(complementos.total, 15)
        nombres_tamanos = [t.nombre for t in services.obtener_tamanos_disponibles()]
        self.assertEqual(nombres_tamanos, ["Nro 0", "Nro 1", "Nro 2"])

    def test_reutiliza_las_imagenes_base_con_texto_alternativo(self):
        self.cargar()

        usadas = {imagen.imagen.public_id for imagen in ImagenProducto.objects.all()}
        self.assertEqual(usadas, {imagen["public_id"] for imagen in IMAGENES_BASE})
        self.assertEqual(ImagenProducto.objects.filter(es_principal=True).count(), 22)
        imagen = ImagenProducto.objects.get(producto__slug="palmera-datilera", es_principal=True)
        self.assertIn("Palmera datilera", imagen.texto_alternativo)
        pesebre = ImagenProducto.objects.get(
            producto__slug="pesebre-colonial-arequipeno", es_principal=True
        )
        self.assertIn("Sagrada Familia", pesebre.texto_alternativo)
        self.assertFalse(Categoria.objects.filter(imagen="").exists())

    def test_ejecutarlo_dos_veces_no_duplica(self):
        self.cargar()
        self.cargar()

        self.assertEqual(Categoria.objects.count(), 7)
        self.assertEqual(Producto.objects.count(), 22)
        self.assertEqual(VarianteProducto.objects.count(), 40)
        self.assertEqual(ImagenProducto.objects.count(), 44)

    def test_limpiar_solo_borra_los_datos_de_prueba(self):
        self.cargar()
        ajena = crear_categoria(nombre="Regalos")
        palmeras = Categoria.objects.get(slug="palmeras")
        propio = crear_producto(palmeras, nombre="Producto real")
        VarianteProducto.objects.filter(sku="PINO-FRONDOSO-NRO-1").update(precio="1.00")

        salida = self.cargar("--limpiar")

        self.assertIn("Limpieza: 22 productos y 5 categorías", salida)
        self.assertEqual(Producto.objects.count(), 23)
        self.assertTrue(Categoria.objects.filter(pk=ajena.pk).exists())
        self.assertTrue(Producto.objects.filter(pk=propio.pk).exists())
        self.assertEqual(
            str(VarianteProducto.objects.get(sku="PINO-FRONDOSO-NRO-1").precio), "14.90"
        )

    def test_limpiar_tambien_borra_el_seed_anterior(self):
        luces = crear_categoria(nombre="Luces")
        crear_producto(luces, nombre="Guirnalda LED cálida 10 m")
        decoracion = crear_categoria(nombre="Decoración de mesa")

        self.cargar("--limpiar")

        self.assertFalse(Categoria.objects.filter(pk__in=[luces.pk, decoracion.pk]).exists())
        self.assertFalse(Producto.objects.filter(slug="guirnalda-led-calida-10-m").exists())

    def subida_falsa(self, contenido, public_id, **opciones):
        self.subidas.append((public_id, opciones, Image.open(BytesIO(contenido)).size))
        return {"version": 7, "public_id": public_id, "format": "png"}

    def cargar_con_relleno(self, *args):
        self.subidas = []
        with mock.patch("cloudinary.uploader.upload", side_effect=self.subida_falsa):
            return self.cargar("--imagenes-relleno", *args)

    def test_imagenes_relleno_por_categoria_y_producto(self):
        salida = self.cargar_con_relleno()

        self.assertIn("29 imagen(es) de relleno", salida)
        self.assertEqual(len(self.subidas), 29)
        public_id, opciones, tamano = next(
            subida for subida in self.subidas if subida[0].endswith("casa-colonial-con-balcon")
        )
        self.assertEqual(public_id, "belenes-joshua/productos/casa-colonial-con-balcon")
        self.assertEqual(tamano, (800, 800))
        self.assertFalse(opciones["overwrite"])
        self.assertIn(("belenes-joshua/categorias/palmeras", mock.ANY, (1200, 800)), self.subidas)

        casa = ImagenProducto.objects.get(
            producto__slug="casa-colonial-con-balcon", es_principal=True
        )
        self.assertEqual(casa.imagen.public_id, "belenes-joshua/productos/casa-colonial-con-balcon")
        self.assertIn("Casa colonial con balcón", casa.texto_alternativo)
        self.assertEqual(
            Categoria.objects.get(slug="palmeras").imagen.public_id,
            "belenes-joshua/categorias/palmeras",
        )

    def test_galeria_reutiliza_imagenes_ya_subidas_de_otros_productos(self):
        self.cargar_con_relleno()
        self.cargar_con_relleno()

        self.assertEqual(len(self.subidas), 29)
        self.assertEqual(ImagenProducto.objects.count(), 22 * 5)
        casa = Producto.objects.get(slug="casa-colonial-con-balcon")
        galeria = list(casa.imagenes.all())
        self.assertTrue(galeria[0].es_principal)
        self.assertEqual([imagen.orden for imagen in galeria[1:]], [1, 2, 3, 4])
        public_ids = [imagen.imagen.public_id for imagen in galeria]
        self.assertEqual(len(set(public_ids)), 5)
        self.assertTrue(all(p.startswith("belenes-joshua/productos/") for p in public_ids))
        for imagen in galeria[1:]:
            with self.subTest(public_id=imagen.imagen.public_id):
                origen = ImagenProducto.objects.get(imagen=imagen.imagen, es_principal=True)
                self.assertEqual(imagen.texto_alternativo, origen.texto_alternativo)

    def test_galeria_con_una_sola_imagen_base_no_repite_la_principal(self):
        with mock.patch(f"{COMANDO}.obtener_imagenes_base", return_value=IMAGENES_BASE[:1]):
            self.cargar()

        self.assertEqual(ImagenProducto.objects.count(), 22)
        self.assertFalse(ImagenProducto.objects.filter(es_principal=False).exists())

    def test_sin_la_opcion_conserva_las_imagenes_de_relleno(self):
        self.cargar_con_relleno()
        self.cargar()

        self.assertFalse(
            ImagenProducto.objects.filter(imagen__startswith="belenes-joshua/base/").exists()
        )
        self.assertEqual(
            Categoria.objects.get(slug="pesebres").imagen.public_id,
            "belenes-joshua/categorias/pesebres",
        )

    def test_relleno_no_necesita_imagenes_base(self):
        with mock.patch(f"{COMANDO}.obtener_imagenes_base", return_value=[]):
            self.cargar_con_relleno()
        self.assertEqual(Producto.objects.count(), 22)

    def test_sin_imagenes_base_avisa_como_subirlas(self):
        with mock.patch(f"{COMANDO}.obtener_imagenes_base", return_value=[]):
            with self.assertRaisesMessage(CommandError, "subir_imagenes_base"):
                self.cargar()
        self.assertFalse(Producto.objects.exists())
