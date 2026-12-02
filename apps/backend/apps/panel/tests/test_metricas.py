from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from apps.catalogo.tests.fabricas import crear_producto
from apps.facturacion.models import EstadoPedido
from apps.facturacion.tests.fabricas import configurar_tienda, crear_pedido
from apps.inventario import services as inventario
from apps.panel import services
from apps.panel.tests.utilidades import cliente_api, crear_personal, crear_venta, en_lima

AHORA = en_lima(2026, 11, 20, 15)
HOY = AHORA.date()


class CalculosTests(TestCase):
    def test_variacion_porcentual(self):
        self.assertEqual(services.variacion_porcentual(Decimal("150"), Decimal("100")), 50.0)
        self.assertEqual(services.variacion_porcentual(Decimal("50"), Decimal("200")), -75.0)
        self.assertEqual(services.variacion_porcentual(Decimal("1"), Decimal("3")), -66.7)
        self.assertIsNone(services.variacion_porcentual(Decimal("80"), Decimal("0")))

    def test_promedio_movil_usa_los_dias_previos_al_periodo(self):
        inicio = HOY - timedelta(days=8)
        por_dia = {inicio + timedelta(days=i): Decimal(i) for i in range(9)}
        serie = services.armar_serie(por_dia, dias=3, ventana=7)
        self.assertEqual(serie["desde"], HOY - timedelta(days=2))
        self.assertEqual([p["total"] for p in serie["puntos"]], [6, 7, 8])
        # (0+1+...+6)/7 = 3, (1..7)/7 = 4, (2..8)/7 = 5
        self.assertEqual(
            [p["promedio_movil"] for p in serie["puntos"]],
            [Decimal("3.00"), Decimal("4.00"), Decimal("5.00")],
        )
        self.assertEqual(serie["total"], Decimal("21"))


class MetricasTests(TestCase):
    def setUp(self):
        configurar_tienda(meta_ventas_mensual=Decimal("1000.00"))
        self.admin = crear_personal("administrador")

    def metricas(self, usuario=None):
        return services.obtener_metricas(usuario or self.admin, ahora=AHORA)

    def test_pendientes_y_urgentes(self):
        crear_pedido(codigo="BJ-2026-0001", expira_en=AHORA + timedelta(hours=2))
        crear_pedido(codigo="BJ-2026-0002", expira_en=AHORA + timedelta(hours=5, minutes=59))
        crear_pedido(codigo="BJ-2026-0003", expira_en=AHORA + timedelta(hours=30))
        crear_pedido(codigo="BJ-2026-0004", estado=EstadoPedido.CONFIRMADO)
        pedidos = self.metricas()["pedidos"]
        self.assertEqual((pedidos["pendientes"], pedidos["urgentes"]), (3, 2))

    def test_ventas_de_hoy_ayer_y_mes(self):
        crear_venta("100.00", en_lima(2026, 11, 20, 9))
        crear_venta("50.00", en_lima(2026, 11, 20, 0, 5), estado=EstadoPedido.ENTREGADO)
        crear_venta("100.00", en_lima(2026, 11, 19, 23, 50), estado=EstadoPedido.ENVIADO)
        crear_venta("200.00", en_lima(2026, 11, 2), estado=EstadoPedido.LISTO_PARA_RECOJO)
        crear_venta("999.00", en_lima(2026, 10, 31, 23))
        crear_venta("500.00", en_lima(2026, 11, 20, 10), estado=EstadoPedido.CANCELADO)
        crear_pedido(codigo="BJ-2026-0100", total="70.00", subtotal="70.00")

        ventas = self.metricas()["ventas"]
        self.assertEqual(ventas["hoy"], Decimal("150.00"))
        self.assertEqual(ventas["ayer"], Decimal("100.00"))
        self.assertEqual(ventas["variacion_porcentaje"], 50.0)
        self.assertEqual(ventas["mes"], Decimal("450.00"))
        self.assertEqual(ventas["meta_mensual"], Decimal("1000.00"))
        self.assertEqual(ventas["porcentaje_meta"], 45.0)

    def test_sin_meta_el_porcentaje_es_null(self):
        configurar_tienda(meta_ventas_mensual=None)
        crear_venta("10.00", AHORA)
        ventas = self.metricas()["ventas"]
        self.assertIsNone(ventas["meta_mensual"])
        self.assertIsNone(ventas["porcentaje_meta"])

    def test_series_de_30_y_7_dias(self):
        crear_venta("70.00", en_lima(2026, 11, 20, 8))
        crear_venta("140.00", en_lima(2026, 11, 14, 8))
        crear_venta("700.00", en_lima(2026, 10, 18, 8))
        ventas = self.metricas()["ventas"]

        serie_7 = ventas["serie_7_dias"]
        self.assertEqual(len(serie_7["puntos"]), 7)
        self.assertEqual(serie_7["desde"], HOY - timedelta(days=6))
        self.assertEqual(serie_7["hasta"], HOY)
        self.assertEqual(serie_7["total"], Decimal("210.00"))
        self.assertEqual(serie_7["puntos"][-1]["total"], Decimal("70.00"))
        self.assertEqual(serie_7["puntos"][-1]["promedio_movil"], Decimal("30.00"))

        serie_30 = ventas["serie_30_dias"]
        self.assertEqual(len(serie_30["puntos"]), 30)
        self.assertEqual(serie_30["desde"], HOY - timedelta(days=29))
        # La venta del 18/10 queda fuera del período (empieza el 22/10), pero entra en su promedio.
        self.assertEqual(serie_30["total"], Decimal("210.00"))
        self.assertEqual(serie_30["puntos"][0]["promedio_movil"], Decimal("100.00"))

    def test_stock_bajo(self):
        producto = crear_producto(
            nombre="Árbol nevado",
            variantes=[
                {"nombre": "Nro 1", "precio": "60.00"},
                {"nombre": "Nro 2", "precio": "90.00"},
            ],
        )
        baja, ok = producto.variantes.order_by("orden", "id")
        inventario.ajustar_stock(baja.pk, 2, "Carga")
        inventario.ajustar_stock(ok.pk, 30, "Carga")
        bloque = self.metricas()["inventario"]
        self.assertEqual(bloque["stock_bajo"], 1)
        variante = bloque["variantes"][0]
        self.assertEqual(
            (variante.producto, variante.tamano, variante.vendible, variante.umbral_stock_bajo),
            ("Árbol nevado", "Nro 1", 2, 3),
        )

    def test_bloques_segun_capacidad(self):
        casos = {
            "administrador": {"pedidos", "ventas", "inventario", "contacto"},
            "pedidos": {"pedidos", "ventas", "contacto"},
            "inventario": {"inventario"},
            "catalogo": set(),
        }
        for rol, visibles in casos.items():
            with self.subTest(rol=rol):
                usuario = self.admin if rol == "administrador" else crear_personal(rol)
                metricas = self.metricas(usuario)
                self.assertEqual({k for k, v in metricas.items() if v is not None}, visibles)

    def test_endpoint(self):
        crear_venta("12.50", timezone.now())
        cuerpo = cliente_api(self.admin).get("/api/panel/metricas/").json()
        self.assertEqual(cuerpo["ventas"]["hoy"], "12.50")
        self.assertEqual(len(cuerpo["ventas"]["serie_30_dias"]["puntos"]), 30)
        self.assertEqual(
            set(cuerpo["ventas"]["serie_7_dias"]["puntos"][0]),
            {"fecha", "total", "promedio_movil"},
        )
        self.assertEqual(cuerpo["inventario"], {"stock_bajo": 0, "variantes": []})
        catalogo = cliente_api(crear_personal("catalogo")).get("/api/panel/metricas/").json()
        self.assertEqual(
            catalogo, {"pedidos": None, "ventas": None, "inventario": None, "contacto": None}
        )
