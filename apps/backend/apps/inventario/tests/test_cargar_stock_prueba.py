from io import StringIO
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils.text import slugify

from apps.catalogo import services as catalogo
from apps.catalogo.management.commands.cargar_datos_prueba import CATALOGO, _categorias_planas
from apps.inventario import services
from apps.inventario.management.commands.cargar_stock_prueba import PRODUCTOS_DE_PRUEBA
from apps.inventario.models import MovimientoInventario, Stock, TipoMovimiento

IMAGENES_BASE = [{"nombre": "a.png", "public_id": "belenes-joshua/base/a", "url": "u"}]


def ejecutar(nombre):
    salida = StringIO()
    call_command(nombre, stdout=salida)
    return salida.getvalue()


class CargarStockPruebaTests(TestCase):
    def setUp(self):
        with mock.patch(
            "apps.catalogo.management.commands.cargar_datos_prueba.obtener_imagenes_base",
            return_value=IMAGENES_BASE,
        ):
            ejecutar("cargar_datos_prueba")

    def vendible(self, slug, tamano):
        variante = next(
            v
            for v in catalogo.obtener_variantes_por_slug_producto([slug])[slug]
            if v.nombre == tamano
        )
        return services.obtener_stock(variante.id)

    def test_la_lista_coincide_con_los_datos_de_prueba_del_catalogo(self):
        esperados = [
            slugify(producto["nombre"])
            for datos, _ in _categorias_planas()
            for producto in datos["productos"]
        ]
        self.assertTrue(CATALOGO)
        self.assertEqual(sorted(PRODUCTOS_DE_PRUEBA), sorted(esperados))

    def test_asigna_stock_normal_bajo_y_agotado(self):
        salida = ejecutar("cargar_stock_prueba")

        self.assertIn("Stock de prueba listo para 40 variantes", salida)
        self.assertEqual(self.vendible("casa-colonial-con-balcon", "Nro 2"), 0)
        self.assertGreater(self.vendible("casa-colonial-con-balcon", "Nro 1"), 3)
        self.assertEqual(self.vendible("vinedo-en-terrazas", "Único"), 0)
        self.assertEqual(self.vendible("pesebre-colonial-arequipeno", "Nro 2"), 1)
        self.assertEqual(self.vendible("pino-frondoso", "Nro 0"), 3)

        vendibles = services.obtener_stock_multiple(
            [
                v.id
                for vs in catalogo.obtener_variantes_por_slug_producto(PRODUCTOS_DE_PRUEBA).values()
                for v in vs
            ]
        ).values()
        self.assertGreaterEqual(sum(v == 0 for v in vendibles), 2)
        self.assertGreater(sum(v > 3 for v in vendibles), len(vendibles) / 2)
        self.assertEqual(
            set(MovimientoInventario.objects.values_list("tipo", "motivo")),
            {(TipoMovimiento.ENTRADA, "Stock de prueba")},
        )

    def test_ejecutarlo_varias_veces_no_duplica(self):
        ejecutar("cargar_stock_prueba")
        movimientos = MovimientoInventario.objects.count()
        stock = list(
            Stock.objects.order_by("variante_id").values_list("cantidad_disponible", flat=True)
        )

        salida = ejecutar("cargar_stock_prueba")

        self.assertIn("0 entradas nuevas", salida)
        self.assertEqual(MovimientoInventario.objects.count(), movimientos)
        self.assertEqual(
            list(
                Stock.objects.order_by("variante_id").values_list("cantidad_disponible", flat=True)
            ),
            stock,
        )

    def test_sin_catalogo_de_prueba_avisa(self):
        with mock.patch.object(catalogo, "obtener_variantes_por_slug_producto", return_value={}):
            with self.assertRaisesMessage(CommandError, "cargar_datos_prueba"):
                ejecutar("cargar_stock_prueba")
