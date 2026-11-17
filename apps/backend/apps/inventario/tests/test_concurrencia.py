import threading

from django.db import connection
from django.test import TransactionTestCase

from apps.catalogo.tests.fabricas import crear_producto
from apps.inventario import services
from apps.inventario.excepciones import StockInsuficiente
from apps.inventario.models import MovimientoInventario, Stock, TipoMovimiento


class CompraSimultaneaTests(TransactionTestCase):
    def setUp(self):
        self.variante_id = crear_producto(nombre="Casa colonial").variantes.get().pk
        Stock.objects.create(variante_id=self.variante_id, cantidad_disponible=1)

    def en_paralelo(self, operacion, hilos=2):
        barrera = threading.Barrier(hilos)
        resultados = []

        def trabajar(numero):
            try:
                barrera.wait()
                operacion(numero)
                resultados.append("ok")
            except StockInsuficiente:
                resultados.append("sin_stock")
            finally:
                connection.close()

        trabajadores = [threading.Thread(target=trabajar, args=(n,)) for n in range(hilos)]
        for trabajador in trabajadores:
            trabajador.start()
        for trabajador in trabajadores:
            trabajador.join(timeout=30)
        return sorted(resultados)

    def test_dos_compras_de_la_ultima_unidad(self):
        resultados = self.en_paralelo(
            lambda n: services.descontar_stock([(self.variante_id, 1)], referencia=f"P-{n}")
        )

        self.assertEqual(resultados, ["ok", "sin_stock"])
        self.assertEqual(Stock.objects.get().cantidad_disponible, 0)
        self.assertEqual(MovimientoInventario.objects.filter(tipo=TipoMovimiento.VENTA).count(), 1)

    def test_dos_reservas_de_la_ultima_unidad(self):
        resultados = self.en_paralelo(
            lambda n: services.reservar_stock([(self.variante_id, 1)], referencia=f"C-{n}")
        )

        self.assertEqual(resultados, ["ok", "sin_stock"])
        stock = Stock.objects.get()
        self.assertEqual((stock.cantidad_disponible, stock.cantidad_reservada), (1, 1))
