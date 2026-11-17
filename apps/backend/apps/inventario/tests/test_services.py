from datetime import timedelta
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from apps.catalogo.tests.fabricas import crear_categoria, crear_producto
from apps.inventario import services
from apps.inventario.excepciones import (
    CantidadInvalida,
    ReservaInvalida,
    StockInsuficiente,
    VarianteNoExiste,
)
from apps.inventario.models import (
    EstadoReserva,
    MovimientoInventario,
    ReservaStock,
    Stock,
    TipoMovimiento,
)


class BaseInventario(TestCase):
    def setUp(self):
        self.casa = crear_producto(
            crear_categoria(nombre="Casas para villa"),
            nombre="Casa colonial",
            variantes=[{"nombre": "Nro 0"}, {"nombre": "Nro 1"}, {"nombre": "Nro 2"}],
        )
        self.v0, self.v1, self.v2 = self.casa.variantes.order_by("orden").values_list(
            "pk", flat=True
        )

    def stock(self, variante_id):
        return Stock.objects.get(variante_id=variante_id)

    def con_stock(self, variante_id, disponible, reservada=0):
        return Stock.objects.update_or_create(
            variante_id=variante_id,
            defaults={"cantidad_disponible": disponible, "cantidad_reservada": reservada},
        )[0]

    def movimientos(self, **filtros):
        return list(
            MovimientoInventario.objects.filter(**filtros)
            .order_by("id")
            .values_list("variante_id", "tipo", "cantidad", "stock_resultante")
        )


class ConsultasTests(BaseInventario):
    def test_obtener_stock_es_lo_vendible_o_cero(self):
        self.con_stock(self.v0, 10, reservada=4)
        self.assertEqual(services.obtener_stock(self.v0), 6)
        self.assertEqual(services.obtener_stock(self.v1), 0)

    def test_obtener_stock_multiple_en_una_consulta(self):
        self.con_stock(self.v0, 5)
        self.con_stock(self.v1, 2, reservada=2)
        with self.assertNumQueries(1):
            resultado = services.obtener_stock_multiple([self.v0, self.v1, self.v2])
        self.assertEqual(resultado, {self.v0: 5, self.v1: 0, self.v2: 0})

    def test_disponibilidad_por_producto(self):
        sin_stock = crear_producto(nombre="Pozo", variantes=[{"nombre": "Nro 0"}])
        reservado = crear_producto(nombre="Molino", variantes=[{"nombre": "Nro 0"}])
        self.con_stock(self.v2, 1)
        self.con_stock(reservado.variantes.get().pk, 3, reservada=3)

        self.assertEqual(
            services.obtener_disponibilidad_productos([self.casa.pk, sin_stock.pk, reservado.pk]),
            {self.casa.pk: True, sin_stock.pk: False, reservado.pk: False},
        )

    def test_la_disponibilidad_ignora_variantes_inactivas(self):
        self.con_stock(self.v0, 5)
        self.casa.variantes.filter(pk=self.v0).update(activa=False)
        self.assertEqual(
            services.obtener_disponibilidad_productos([self.casa.pk]), {self.casa.pk: False}
        )

    def test_verificar_stock_no_modifica_nada(self):
        self.con_stock(self.v0, 3)
        self.con_stock(self.v1, 5, reservada=4)

        faltantes = services.verificar_stock(
            [(self.v0, 2), (self.v1, 2), (self.v0, 1), (self.v2, 1)]
        )

        self.assertEqual(
            faltantes,
            [
                services.FaltanteStock(self.v1, 2, 1),
                services.FaltanteStock(self.v2, 1, 0),
            ],
        )
        self.assertEqual(self.stock(self.v1).cantidad_reservada, 4)
        self.assertFalse(MovimientoInventario.objects.exists())


class EntradaYAjusteTests(BaseInventario):
    def test_entrada_crea_el_stock_y_registra_el_movimiento(self):
        resultado = services.registrar_entrada(self.v0, 10, "Compra al taller", usuario_id=7)
        services.registrar_entrada(self.v0, 5, "Segunda entrega")

        self.assertEqual(resultado, services.StockDatos(self.v0, 10, 0, 10))
        self.assertEqual(self.stock(self.v0).cantidad_disponible, 15)
        self.assertEqual(
            self.movimientos(),
            [
                (self.v0, TipoMovimiento.ENTRADA, 10, 10),
                (self.v0, TipoMovimiento.ENTRADA, 5, 15),
            ],
        )
        primero = MovimientoInventario.objects.order_by("id").first()
        self.assertEqual((primero.motivo, primero.usuario_id), ("Compra al taller", 7))

    def test_ajuste_hacia_arriba_y_hacia_abajo(self):
        self.con_stock(self.v0, 10, reservada=2)

        services.ajustar_stock(self.v0, 12, "Conteo físico")
        resultado = services.ajustar_stock(self.v0, 4, "Piezas dañadas")
        services.ajustar_stock(self.v0, 4, "Sin cambios")

        self.assertEqual(resultado, services.StockDatos(self.v0, 4, 2, 2))
        self.assertEqual(
            self.movimientos(),
            [
                (self.v0, TipoMovimiento.AJUSTE_POSITIVO, 2, 12),
                (self.v0, TipoMovimiento.AJUSTE_NEGATIVO, 8, 4),
            ],
        )

    def test_el_ajuste_no_baja_de_lo_reservado_ni_de_cero(self):
        self.con_stock(self.v0, 10, reservada=3)
        with self.assertRaisesMessage(CantidadInvalida, "reservado (3)"):
            services.ajustar_stock(self.v0, 2, "Conteo")
        with self.assertRaises(CantidadInvalida):
            services.ajustar_stock(self.v0, -1, "Conteo")
        self.assertEqual(self.stock(self.v0).cantidad_disponible, 10)

    def test_cantidades_invalidas(self):
        for cantidad in (0, -3, 1.5, "2", True):
            with self.subTest(cantidad=cantidad), self.assertRaises(CantidadInvalida):
                services.registrar_entrada(self.v0, cantidad, "Compra")
        self.assertFalse(Stock.objects.exists())

    def test_variante_inexistente(self):
        for operacion in (
            lambda: services.registrar_entrada(999_999, 1, "Compra"),
            lambda: services.ajustar_stock(999_999, 1, "Conteo"),
            lambda: services.devolver_stock([(999_999, 1)], "P-1"),
        ):
            with self.subTest(), self.assertRaises(VarianteNoExiste) as contexto:
                operacion()
            self.assertEqual(contexto.exception.variante_id, 999_999)
        self.assertFalse(Stock.objects.exists())


class DescontarYDevolverTests(BaseInventario):
    def test_descontar_actualiza_y_registra_la_venta(self):
        self.con_stock(self.v0, 5)
        self.con_stock(self.v1, 3)

        services.descontar_stock([(self.v1, 1), (self.v0, 2), (self.v1, 1)], referencia="P-100")

        self.assertEqual(self.stock(self.v0).cantidad_disponible, 3)
        self.assertEqual(self.stock(self.v1).cantidad_disponible, 1)
        self.assertEqual(
            self.movimientos(referencia="P-100"),
            [
                (self.v0, TipoMovimiento.VENTA, 2, 3),
                (self.v1, TipoMovimiento.VENTA, 2, 1),
            ],
        )

    def test_todo_o_nada(self):
        self.con_stock(self.v0, 5)
        self.con_stock(self.v1, 1)

        with self.assertRaises(StockInsuficiente) as contexto:
            services.descontar_stock([(self.v0, 2), (self.v1, 2)], referencia="P-101")

        error = contexto.exception
        self.assertEqual((error.variante_id, error.pedido, error.disponible), (self.v1, 2, 1))
        self.assertEqual(self.stock(self.v0).cantidad_disponible, 5)
        self.assertEqual(self.stock(self.v1).cantidad_disponible, 1)
        self.assertFalse(MovimientoInventario.objects.exists())

    def test_no_vende_lo_reservado_ni_lo_que_no_existe(self):
        self.con_stock(self.v0, 3, reservada=2)
        with self.assertRaises(StockInsuficiente):
            services.descontar_stock([(self.v0, 2)], referencia="P-102")
        with self.assertRaises(StockInsuficiente) as contexto:
            services.descontar_stock([(self.v2, 1)], referencia="P-102")
        self.assertEqual(contexto.exception.disponible, 0)

    def test_el_stock_nunca_queda_negativo(self):
        self.con_stock(self.v0, 2)
        services.descontar_stock([(self.v0, 2)], referencia="P-103")
        for operacion in (
            lambda: services.descontar_stock([(self.v0, 1)], referencia="P-104"),
            lambda: services.reservar_stock([(self.v0, 1)], referencia="C-1"),
        ):
            with self.subTest(), self.assertRaises(StockInsuficiente):
                operacion()
        stock = self.stock(self.v0)
        self.assertEqual((stock.cantidad_disponible, stock.cantidad_reservada), (0, 0))

    def test_devolver_suma_y_registra(self):
        self.con_stock(self.v0, 1)
        services.devolver_stock([(self.v0, 2), (self.v1, 1)], referencia="P-105")
        self.assertEqual(self.stock(self.v0).cantidad_disponible, 3)
        self.assertEqual(self.stock(self.v1).cantidad_disponible, 1)
        self.assertEqual(
            self.movimientos(tipo=TipoMovimiento.DEVOLUCION),
            [
                (self.v0, TipoMovimiento.DEVOLUCION, 2, 3),
                (self.v1, TipoMovimiento.DEVOLUCION, 1, 1),
            ],
        )


class ReservasTests(BaseInventario):
    def setUp(self):
        super().setUp()
        self.con_stock(self.v0, 5)
        self.con_stock(self.v1, 2)

    def estado(self, variante_id):
        stock = self.stock(variante_id)
        return stock.cantidad_disponible, stock.cantidad_reservada, stock.cantidad_vendible

    def test_reservar_aparta_el_stock(self):
        antes = timezone.now()
        expira_en = services.reservar_stock([(self.v0, 2), (self.v1, 2)], referencia="C-1")

        self.assertEqual(self.estado(self.v0), (5, 2, 3))
        self.assertEqual(self.estado(self.v1), (2, 2, 0))
        self.assertAlmostEqual(expira_en, antes + timedelta(minutes=15), delta=timedelta(seconds=5))
        self.assertEqual(ReservaStock.objects.filter(estado=EstadoReserva.ACTIVA).count(), 2)
        self.assertEqual(services.obtener_stock(self.v1), 0)
        self.assertEqual(len(self.movimientos(tipo=TipoMovimiento.RESERVA)), 2)

    def test_reservar_es_todo_o_nada(self):
        with self.assertRaises(StockInsuficiente):
            services.reservar_stock([(self.v0, 2), (self.v1, 3)], referencia="C-2")
        self.assertEqual(self.estado(self.v0), (5, 0, 5))
        self.assertFalse(ReservaStock.objects.exists())

    def test_una_reserva_activa_por_referencia(self):
        services.reservar_stock([(self.v0, 1)], referencia="C-3")
        with self.assertRaises(ReservaInvalida):
            services.reservar_stock([(self.v1, 1)], referencia="C-3")

    def test_confirmar_convierte_la_reserva_en_venta(self):
        services.reservar_stock([(self.v0, 2), (self.v1, 1)], referencia="C-4")

        services.confirmar_reserva("C-4")

        self.assertEqual(self.estado(self.v0), (3, 0, 3))
        self.assertEqual(self.estado(self.v1), (1, 0, 1))
        self.assertEqual(
            set(ReservaStock.objects.values_list("estado", flat=True)), {EstadoReserva.CONFIRMADA}
        )
        self.assertEqual(
            self.movimientos(tipo=TipoMovimiento.VENTA),
            [(self.v0, TipoMovimiento.VENTA, 2, 3), (self.v1, TipoMovimiento.VENTA, 1, 1)],
        )
        with self.assertRaises(ReservaInvalida):
            services.confirmar_reserva("C-4")

    def test_liberar_devuelve_lo_reservado(self):
        services.reservar_stock([(self.v0, 2)], referencia="C-5")

        services.liberar_reserva("C-5")

        self.assertEqual(self.estado(self.v0), (5, 0, 5))
        self.assertEqual(ReservaStock.objects.get().estado, EstadoReserva.LIBERADA)
        self.assertEqual(len(self.movimientos(tipo=TipoMovimiento.LIBERACION_RESERVA)), 1)
        with self.assertRaises(ReservaInvalida):
            services.liberar_reserva("C-5")
        services.reservar_stock([(self.v0, 1)], referencia="C-5")

    def test_no_se_confirma_una_reserva_vencida(self):
        services.reservar_stock([(self.v0, 2)], referencia="C-6", minutos=15)
        con_retraso = timezone.now() + timedelta(minutes=16)
        with mock.patch("apps.inventario.services.timezone.now", return_value=con_retraso):
            with self.assertRaisesMessage(ReservaInvalida, "venció"):
                services.confirmar_reserva("C-6")
        self.assertEqual(self.estado(self.v0), (5, 2, 3))

    def test_vencer_reservas_expiradas(self):
        services.reservar_stock([(self.v0, 2), (self.v1, 1)], referencia="C-7", minutos=5)
        services.reservar_stock([(self.v0, 1)], referencia="C-8", minutos=60)
        con_retraso = timezone.now() + timedelta(minutes=10)

        with mock.patch("apps.inventario.services.timezone.now", return_value=con_retraso):
            salida = StringIO()
            call_command("liberar_reservas_vencidas", stdout=salida)

        self.assertIn("Reservas vencidas liberadas: 2.", salida.getvalue())
        self.assertEqual(self.estado(self.v0), (5, 1, 4))
        self.assertEqual(self.estado(self.v1), (2, 0, 2))
        self.assertEqual(
            dict(ReservaStock.objects.values_list("referencia", "estado").distinct()),
            {"C-7": EstadoReserva.VENCIDA, "C-8": EstadoReserva.ACTIVA},
        )
        motivos = set(
            MovimientoInventario.objects.filter(tipo=TipoMovimiento.LIBERACION_RESERVA).values_list(
                "motivo", flat=True
            )
        )
        self.assertEqual(motivos, {"Reserva vencida"})
        self.assertEqual(services.liberar_reservas_vencidas(), 0)
