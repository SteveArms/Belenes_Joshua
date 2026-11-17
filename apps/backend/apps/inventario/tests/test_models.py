from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.inventario.models import (
    EstadoReserva,
    EstadoStock,
    MovimientoInventario,
    ReservaStock,
    Stock,
    TipoMovimiento,
)


class StockTests(TestCase):
    def test_propiedades_y_estado(self):
        casos = [
            (10, 0, 10, EstadoStock.OK),
            (10, 6, 4, EstadoStock.OK),
            (10, 7, 3, EstadoStock.STOCK_BAJO),
            (1, 0, 1, EstadoStock.STOCK_BAJO),
            (5, 5, 0, EstadoStock.AGOTADO),
            (0, 0, 0, EstadoStock.AGOTADO),
        ]
        for disponible, reservada, vendible, estado in casos:
            with self.subTest(disponible=disponible, reservada=reservada):
                stock = Stock(cantidad_disponible=disponible, cantidad_reservada=reservada)
                self.assertEqual(stock.cantidad_vendible, vendible)
                self.assertEqual(stock.estado, estado)
                self.assertEqual(stock.esta_agotado, estado == EstadoStock.AGOTADO)
                self.assertEqual(stock.stock_bajo, estado == EstadoStock.STOCK_BAJO)

    def test_umbral_por_defecto_y_personalizado(self):
        self.assertEqual(Stock.objects.create(variante_id=1).umbral_stock_bajo, 3)
        stock = Stock(cantidad_disponible=8, umbral_stock_bajo=10)
        self.assertTrue(stock.stock_bajo)

    def test_una_fila_por_variante(self):
        Stock.objects.create(variante_id=7)
        with self.assertRaises(IntegrityError):
            Stock.objects.create(variante_id=7)

    def test_las_cantidades_nunca_son_negativas(self):
        for campos in (
            {"cantidad_disponible": -1},
            {"cantidad_reservada": -1},
            {"cantidad_disponible": 2, "cantidad_reservada": 3},
        ):
            with self.subTest(campos=campos), self.assertRaises(IntegrityError):
                with transaction.atomic():
                    Stock.objects.create(variante_id=1, **campos)

    def test_full_clean_explica_la_restriccion(self):
        stock = Stock(variante_id=1, cantidad_disponible=2, cantidad_reservada=3)
        with self.assertRaisesMessage(ValidationError, "No se puede reservar más de lo disponible"):
            stock.full_clean()


class MovimientoInventarioTests(TestCase):
    def setUp(self):
        self.movimiento = MovimientoInventario.objects.create(
            variante_id=1,
            tipo=TipoMovimiento.ENTRADA,
            cantidad=5,
            stock_resultante=5,
            motivo="Compra al taller",
        )

    def test_no_se_puede_modificar_ni_eliminar(self):
        self.movimiento.cantidad = 50
        with self.assertRaisesMessage(ValidationError, "no se puede modificar"):
            self.movimiento.save()
        with self.assertRaisesMessage(ValidationError, "no se puede eliminar"):
            self.movimiento.delete()
        self.movimiento.refresh_from_db()
        self.assertEqual(self.movimiento.cantidad, 5)

    def test_cantidad_mayor_que_cero(self):
        with self.assertRaises(IntegrityError):
            MovimientoInventario.objects.create(
                variante_id=1, tipo=TipoMovimiento.VENTA, cantidad=0, stock_resultante=5
            )

    def test_los_mas_recientes_primero(self):
        segundo = MovimientoInventario.objects.create(
            variante_id=1, tipo=TipoMovimiento.VENTA, cantidad=1, stock_resultante=4
        )
        self.assertEqual(list(MovimientoInventario.objects.all()), [segundo, self.movimiento])
        self.assertEqual(str(segundo), "Venta de 1 (variante 1)")


class ReservaStockTests(TestCase):
    def crear(self, **campos):
        datos = {
            "variante_id": 1,
            "cantidad": 2,
            "referencia": "checkout-abc",
            "expira_en": timezone.now() + timedelta(minutes=15),
            **campos,
        }
        return ReservaStock.objects.create(**datos)

    def test_por_defecto_activa(self):
        self.assertEqual(self.crear().estado, EstadoReserva.ACTIVA)

    def test_una_activa_por_checkout_y_variante(self):
        self.crear()
        self.crear(variante_id=2)
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.crear()

    def test_admite_nuevas_reservas_tras_liberar(self):
        self.crear(estado=EstadoReserva.LIBERADA)
        self.crear(estado=EstadoReserva.VENCIDA)
        self.crear()
        self.assertEqual(ReservaStock.objects.count(), 3)

    def test_cantidad_mayor_que_cero(self):
        with self.assertRaises(IntegrityError):
            self.crear(cantidad=0)
