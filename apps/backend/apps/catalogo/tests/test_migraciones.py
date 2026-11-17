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
