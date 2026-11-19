from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase
from django.utils import timezone

from apps.carrito import services as carrito
from apps.carrito.excepciones import CarritoNoActivo, CarritoNoValido, CarritoVacio
from apps.carrito.services import ItemParaPedido
from apps.facturacion import services
from apps.facturacion.excepciones import (
    DatosPedidoInvalidos,
    LimitePedidosPendientes,
    StockInsuficientePedido,
)
from apps.facturacion.models import EstadoPedido, MetodoEntrega, Pedido
from apps.facturacion.tests.fabricas import (
    CLIENTE,
    DIRECCION,
    configurar_tienda,
    crear_carrito_con,
    crear_variante_con_stock,
)
from apps.inventario import services as inventario

RECOJO = MetodoEntrega.RECOJO_LOCAL
ENVIO = MetodoEntrega.ENVIO_DOMICILIO


class BasePedidoTests(TestCase):
    def setUp(self):
        configurar_tienda()
        self.esfera = crear_variante_con_stock("Esfera roja", "19.90", "Nro 1")
        self.casa = crear_variante_con_stock("Casa colonial", "45.00", stock=2)
        self.carrito = crear_carrito_con((self.esfera, 2), (self.casa, 1), usuario_id=7)

    def crear(self, metodo=RECOJO, carrito_=None, usuario_id=7, **datos):
        return services.crear_pedido(
            carrito_ or self.carrito, {**CLIENTE, **datos}, metodo, usuario_id=usuario_id
        )

    def vendibles(self):
        stock = inventario.obtener_stock_multiple([self.esfera.pk, self.casa.pk])
        return stock[self.esfera.pk], stock[self.casa.pk]

    def assertNadaCreado(self):
        self.assertFalse(Pedido.objects.exists())
        self.assertEqual(self.vendibles(), (5, 2))
        self.carrito.refresh_from_db()
        self.assertEqual(self.carrito.estado, "activo")


class CrearPedidoTests(BasePedidoTests):
    def test_crea_el_pedido_y_reserva_el_stock(self):
        antes = timezone.now()
        pedido = self.crear()

        self.assertRegex(pedido.codigo, rf"^BJ-{timezone.localdate().year}-0001$")
        self.assertEqual(pedido.estado, EstadoPedido.PENDIENTE)
        self.assertEqual(pedido.usuario_id, 7)
        self.assertEqual(pedido.subtotal, Decimal("84.80"))
        self.assertEqual(pedido.costo_envio, Decimal("0.00"))
        self.assertEqual(pedido.total, Decimal("84.80"))
        self.assertEqual(self.vendibles(), (3, 1))
        self.assertAlmostEqual(
            pedido.expira_en, antes + timedelta(hours=48), delta=timedelta(minutes=1)
        )

    def test_congela_nombres_y_precios(self):
        pedido = self.crear()
        lineas = list(
            pedido.lineas.values_list(
                "variante_id",
                "nombre_producto",
                "nombre_variante",
                "precio_unitario",
                "cantidad",
                "subtotal",
            )
        )
        self.assertEqual(
            lineas,
            [
                (self.esfera.pk, "Esfera roja", "Nro 1", Decimal("19.90"), 2, Decimal("39.80")),
                (self.casa.pk, "Casa colonial", "Único", Decimal("45.00"), 1, Decimal("45.00")),
            ],
        )
        self.assertEqual(pedido.lineas.first().sku, self.esfera.sku)

    def test_registra_el_historial_y_convierte_el_carrito(self):
        pedido = self.crear()
        self.assertEqual(
            list(pedido.historial.values_list("estado_anterior", "estado_nuevo", "usuario_id")),
            [("", EstadoPedido.PENDIENTE, 7)],
        )
        self.carrito.refresh_from_db()
        self.assertEqual(self.carrito.estado, "convertido")
        with self.assertRaises(CarritoNoActivo):
            self.crear()

    def test_envio_a_domicilio_cobra_el_costo_configurado(self):
        pedido = self.crear(ENVIO, **DIRECCION)
        self.assertEqual(pedido.costo_envio, Decimal("20.00"))
        self.assertEqual(pedido.total, Decimal("104.80"))
        self.assertEqual(pedido.distrito, "Miraflores")

    def test_el_costo_de_envio_sale_de_la_configuracion(self):
        configurar_tienda(costo_envio_domicilio=Decimal("15.50"))
        self.assertEqual(self.crear(ENVIO, **DIRECCION).costo_envio, Decimal("15.50"))

    def test_recojo_ignora_la_direccion(self):
        pedido = self.crear(RECOJO, **DIRECCION)
        self.assertEqual((pedido.direccion, pedido.costo_envio), ("", Decimal("0.00")))

    def test_pedido_de_invitado(self):
        invitado = crear_carrito_con((self.esfera, 1))
        pedido = self.crear(carrito_=invitado, usuario_id=None)
        self.assertIsNone(pedido.usuario_id)
        self.assertEqual(pedido.total, Decimal("19.90"))

    def test_normaliza_el_telefono(self):
        self.assertEqual(self.crear(telefono=" 987 654-321 ").telefono, "987654321")

    def test_envio_sin_direccion_se_rechaza(self):
        with self.assertRaises(DatosPedidoInvalidos) as error:
            self.crear(ENVIO, direccion="", distrito="  ", referencia="")
        self.assertEqual(set(error.exception.campos), {"direccion", "distrito", "referencia"})
        self.assertNadaCreado()

    def test_datos_del_cliente_invalidos(self):
        with self.assertRaises(DatosPedidoInvalidos) as error:
            self.crear(nombre_completo="", telefono="812345678", email="no-es-correo")
        self.assertEqual(set(error.exception.campos), {"nombre_completo", "telefono", "email"})
        self.assertNadaCreado()

    def test_metodo_de_entrega_desconocido(self):
        with self.assertRaises(DatosPedidoInvalidos):
            self.crear("delivery_por_drone")
        self.assertNadaCreado()

    def test_carrito_vacio(self):
        with self.assertRaises(CarritoVacio):
            self.crear(carrito_=carrito.obtener_o_crear_carrito(usuario_id=8))

    def test_el_carrito_detecta_la_falta_de_stock(self):
        inventario.ajustar_stock(self.esfera.pk, 1, "Rotura")
        with self.assertRaises(CarritoNoValido):
            self.crear()
        self.assertFalse(Pedido.objects.exists())

    def test_sin_stock_al_reservar_no_crea_nada(self):
        items = [
            ItemParaPedido(self.esfera.pk, 6, Decimal("19.90")),
            ItemParaPedido(self.casa.pk, 1, Decimal("45.00")),
        ]
        with (
            mock.patch.object(carrito, "validar_para_checkout", return_value=items),
            self.assertRaises(StockInsuficientePedido) as error,
        ):
            self.crear()

        self.assertEqual(
            error.exception.faltantes,
            [{"variante_id": self.esfera.pk, "pedido": 6, "disponible": 5}],
        )
        self.assertNadaCreado()
        self.assertTrue(self.crear().codigo.endswith("-0001"))

    def test_si_cambia_el_precio_el_pedido_conserva_el_original(self):
        pedido = self.crear()
        self.esfera.precio = Decimal("25.00")
        self.esfera.save()

        pedido.refresh_from_db()
        linea = pedido.lineas.get(variante_id=self.esfera.pk)
        self.assertEqual(linea.precio_unitario, Decimal("19.90"))
        self.assertEqual(pedido.total, Decimal("84.80"))


class LimitePedidosPendientesTests(BasePedidoTests):
    def nuevo_carrito(self, usuario_id=None):
        return crear_carrito_con((self.esfera, 1), usuario_id=usuario_id)

    def test_limite_por_telefono(self):
        for _ in range(3):
            self.crear(carrito_=self.nuevo_carrito(), usuario_id=None)

        with self.assertRaises(LimitePedidosPendientes):
            self.crear(carrito_=self.nuevo_carrito(), usuario_id=None)
        self.assertEqual(Pedido.objects.count(), 3)
        self.crear(carrito_=self.nuevo_carrito(), usuario_id=None, telefono="912345678")

    def test_limite_por_usuario_aunque_cambie_el_telefono(self):
        for telefono in ("911111111", "922222222", "933333333"):
            self.crear(carrito_=self.nuevo_carrito(usuario_id=9), usuario_id=9, telefono=telefono)
        with self.assertRaises(LimitePedidosPendientes):
            self.crear(
                carrito_=self.nuevo_carrito(usuario_id=9), usuario_id=9, telefono="944444444"
            )

    def test_solo_cuentan_los_pendientes(self):
        configurar_tienda(max_pedidos_pendientes_por_telefono=1)
        pedido = self.crear(carrito_=self.nuevo_carrito(), usuario_id=None)
        with self.assertRaises(LimitePedidosPendientes):
            self.crear(carrito_=self.nuevo_carrito(), usuario_id=None)

        services.cambiar_estado(pedido, EstadoPedido.CANCELADO, usuario_id=1)
        self.crear(carrito_=self.nuevo_carrito(), usuario_id=None)
