import re
import threading

from django.db import connection
from django.test import TransactionTestCase

from apps.carrito.excepciones import CarritoNoValido
from apps.facturacion import services
from apps.facturacion.excepciones import StockInsuficientePedido
from apps.facturacion.models import MetodoEntrega, Pedido
from apps.facturacion.tests.fabricas import (
    CLIENTE,
    configurar_tienda,
    crear_carrito_con,
    crear_variante_con_stock,
)
from apps.inventario import services as inventario


def en_paralelo(operaciones):
    barrera = threading.Barrier(len(operaciones))
    resultados = []

    def trabajar(operacion):
        try:
            barrera.wait()
            resultados.append(operacion())
        except (StockInsuficientePedido, CarritoNoValido):
            resultados.append("sin_stock")
        except Exception as error:
            resultados.append(error)
        finally:
            connection.close()

    hilos = [threading.Thread(target=trabajar, args=(op,)) for op in operaciones]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=30)
    return resultados


def pedir(carrito, telefono):
    def operacion():
        datos = {**CLIENTE, "telefono": telefono}
        return services.crear_pedido(carrito, datos, MetodoEntrega.RECOJO_LOCAL).codigo

    return operacion


class PedidosSimultaneosTests(TransactionTestCase):
    def setUp(self):
        configurar_tienda()

    def test_dos_pedidos_por_la_ultima_unidad(self):
        casa = crear_variante_con_stock("Casa colonial", "45.00", stock=1)
        carritos = [crear_carrito_con((casa, 1)) for _ in range(2)]

        resultados = en_paralelo([pedir(carritos[0], "911111111"), pedir(carritos[1], "922222222")])

        self.assertEqual(resultados.count("sin_stock"), 1, resultados)
        self.assertEqual(Pedido.objects.count(), 1)
        self.assertEqual(inventario.obtener_stock(casa.pk), 0)

    def test_los_codigos_no_se_repiten(self):
        esfera = crear_variante_con_stock("Esfera roja", stock=50)
        operaciones = [
            pedir(crear_carrito_con((esfera, 1)), f"9{numero:08d}") for numero in range(6)
        ]

        codigos = en_paralelo(operaciones)

        self.assertTrue(
            all(isinstance(c, str) and re.fullmatch(r"BJ-\d{4}-\d{4}", c) for c in codigos), codigos
        )
        self.assertEqual(len(set(codigos)), 6)
        self.assertEqual(inventario.obtener_stock(esfera.pk), 44)
