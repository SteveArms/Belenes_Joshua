from decimal import Decimal

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

ANTES = [("catalogo", "0003_categorias_jerarquicas_y_variantes")]
DESPUES = [("catalogo", "0005_quitar_precio_de_producto")]


class MigracionVariantesTests(TransactionTestCase):
    def migrar(self, destino):
        executor = MigrationExecutor(connection)
        executor.migrate(destino)
        return executor.loader.project_state(destino).apps

    def setUp(self):
        apps = self.migrar(ANTES)
        Categoria = apps.get_model("catalogo", "Categoria")
        Producto = apps.get_model("catalogo", "Producto")
        categoria = Categoria.objects.create(nombre="Pesebres", slug="pesebres")
        for nombre, slug, precio, anterior in (
            ("Pesebre andino", "pesebre-andino", "189.90", "229.90"),
            ("Portal de sillar", "portal-de-sillar", "219.00", None),
        ):
            Producto.objects.create(
                nombre=nombre,
                slug=slug,
                categoria=categoria,
                precio=Decimal(precio),
                precio_anterior=Decimal(anterior) if anterior else None,
            )

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes("catalogo"))

    def test_crea_la_variante_unico_con_el_precio_anterior(self):
        apps = self.migrar(DESPUES)
        VarianteProducto = apps.get_model("catalogo", "VarianteProducto")

        variantes = VarianteProducto.objects.order_by("producto__slug").values_list(
            "producto__slug", "nombre", "sku", "precio", "precio_anterior", "activa"
        )

        self.assertEqual(
            list(variantes),
            [
                (
                    "pesebre-andino",
                    "Único",
                    "PESEBRE-ANDINO-UNICO",
                    Decimal("189.90"),
                    Decimal("229.90"),
                    True,
                ),
                (
                    "portal-de-sillar",
                    "Único",
                    "PORTAL-DE-SILLAR-UNICO",
                    Decimal("219.00"),
                    None,
                    True,
                ),
            ],
        )

    def test_se_puede_revertir_y_recupera_el_precio(self):
        self.migrar(DESPUES)
        apps = self.migrar(ANTES)
        Producto = apps.get_model("catalogo", "Producto")

        self.assertEqual(
            Producto.objects.get(slug="pesebre-andino").precio_anterior, Decimal("229.90")
        )
        self.assertEqual(Producto.objects.get(slug="portal-de-sillar").precio, Decimal("219.00"))


class MigracionImagenUnicaTests(TransactionTestCase):
    ANTES = [("catalogo", "0005_quitar_precio_de_producto")]
    DESPUES = [("catalogo", "0006_imagen_unica_en_producto")]

    def migrar(self, destino):
        executor = MigrationExecutor(connection)
        executor.migrate(destino)
        return executor.loader.project_state(destino).apps

    def setUp(self):
        apps = self.migrar(self.ANTES)
        Categoria = apps.get_model("catalogo", "Categoria")
        Producto = apps.get_model("catalogo", "Producto")
        ImagenProducto = apps.get_model("catalogo", "ImagenProducto")
        categoria = Categoria.objects.create(nombre="Pesebres", slug="pesebres")
        con_galeria = Producto.objects.create(
            nombre="Pesebre andino", slug="pesebre-andino", categoria=categoria
        )
        sin_principal = Producto.objects.create(
            nombre="Portal de sillar", slug="portal-de-sillar", categoria=categoria
        )
        Producto.objects.create(nombre="Establo", slug="establo", categoria=categoria)
        for producto, nombre, orden, principal in (
            (con_galeria, "lateral", 0, False),
            (con_galeria, "frente", 3, True),
            (sin_principal, "detalle", 2, False),
            (sin_principal, "portada", 1, False),
        ):
            ImagenProducto.objects.create(
                producto=producto,
                imagen=f"catalogo/productos/{nombre}.jpg",
                texto_alternativo=f"Vista {nombre}",
                orden=orden,
                es_principal=principal,
            )

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes("catalogo"))

    def test_conserva_la_principal_o_la_de_menor_orden(self):
        apps = self.migrar(self.DESPUES)
        Producto = apps.get_model("catalogo", "Producto")

        imagenes = {
            p.slug: (str(p.imagen), p.texto_alternativo) for p in Producto.objects.order_by("slug")
        }
        self.assertEqual(
            imagenes,
            {
                "establo": ("", ""),
                "pesebre-andino": ("catalogo/productos/frente", "Vista frente"),
                "portal-de-sillar": ("catalogo/productos/portada", "Vista portada"),
            },
        )

    def test_se_puede_revertir_con_una_imagen_principal(self):
        self.migrar(self.DESPUES)
        apps = self.migrar(self.ANTES)
        ImagenProducto = apps.get_model("catalogo", "ImagenProducto")

        self.assertEqual(
            sorted(ImagenProducto.objects.values_list("producto__slug", "es_principal", "orden")),
            [("pesebre-andino", True, 0), ("portal-de-sillar", True, 0)],
        )
