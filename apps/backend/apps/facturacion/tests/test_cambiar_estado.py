from datetime import timedelta
from unittest import mock

from django.utils import timezone

from apps.facturacion import services
from apps.facturacion.excepciones import MotivoObligatorio, TransicionInvalida
from apps.facturacion.models import EstadoPedido
from apps.facturacion.tests.fabricas import DIRECCION, configurar_tienda, crear_carrito_con
from apps.facturacion.tests.test_crear_pedido import ENVIO, BasePedidoTests
from apps.inventario import services as inventario
from apps.inventario.excepciones import ReservaInvalida

E = EstadoPedido
ADMIN = 1


def despues_de_vencer():
    return mock.patch(
        "django.utils.timezone.now", return_value=timezone.now() + timedelta(hours=49)
    )


class CambiarEstadoTests(BasePedidoTests):
    def recorrer(self, pedido, *estados, comentario=""):
        for estado in estados:
            pedido = services.cambiar_estado(pedido, estado, ADMIN, comentario)
        return pedido

    def historial(self, pedido):
        return list(pedido.historial.values_list("estado_anterior", "estado_nuevo"))

    def test_recorrido_completo_con_recojo(self):
        pedido = self.recorrer(
            self.crear(), E.CONFIRMADO, E.PAGADO, E.LISTO_PARA_RECOJO, E.ENTREGADO
        )
        self.assertEqual(pedido.estado, E.ENTREGADO)
        self.assertEqual(
            self.historial(pedido),
            [
                ("", E.PENDIENTE),
                (E.PENDIENTE, E.CONFIRMADO),
                (E.CONFIRMADO, E.PAGADO),
                (E.PAGADO, E.LISTO_PARA_RECOJO),
                (E.LISTO_PARA_RECOJO, E.ENTREGADO),
            ],
        )
        self.assertEqual(pedido.historial.last().usuario_id, ADMIN)

    def test_recorrido_completo_con_envio(self):
        pedido = self.crear(ENVIO, **DIRECCION)
        pedido = self.recorrer(pedido, E.CONFIRMADO, E.PAGADO, E.ENVIADO, E.ENTREGADO)
        self.assertEqual(pedido.estado, E.ENTREGADO)

    def test_confirmar_descuenta_el_stock_reservado(self):
        pedido = self.recorrer(self.crear(), E.CONFIRMADO)
        self.assertIsNone(pedido.expira_en)
        self.assertEqual(self.vendibles(), (3, 1))
        with self.assertRaises(ReservaInvalida):
            inventario.liberar_reserva(pedido.codigo)

    def test_transiciones_invalidas(self):
        configurar_tienda(max_pedidos_pendientes_por_telefono=20)
        inventario.ajustar_stock(self.esfera.pk, 20, "Prueba")
        casos = [
            ((), E.PAGADO),
            ((), E.ENTREGADO),
            ((), E.VENCIDO),
            ((E.CONFIRMADO,), E.LISTO_PARA_RECOJO),
            ((E.CONFIRMADO, E.PAGADO), E.ENVIADO),
            ((E.CONFIRMADO, E.PAGADO, E.LISTO_PARA_RECOJO), E.CANCELADO),
            ((E.CANCELADO,), E.CONFIRMADO),
        ]
        for previos, destino in casos:
            with self.subTest(previos=previos, destino=destino):
                carrito_ = crear_carrito_con((self.esfera, 1))
                pedido = self.crear(carrito_=carrito_, usuario_id=None)
                pedido = self.recorrer(pedido, *previos, comentario="Prueba")
                cambios = pedido.historial.count()
                with self.assertRaises(TransicionInvalida):
                    services.cambiar_estado(pedido, destino, ADMIN, "Prueba")
                pedido.refresh_from_db()
                self.assertEqual(pedido.historial.count(), cambios)

    def test_envio_no_puede_quedar_listo_para_recojo(self):
        pedido = self.recorrer(self.crear(ENVIO, **DIRECCION), E.CONFIRMADO, E.PAGADO)
        with self.assertRaises(TransicionInvalida):
            services.cambiar_estado(pedido, E.LISTO_PARA_RECOJO, ADMIN)

    def test_cancelar_pendiente_libera_la_reserva(self):
        pedido = self.recorrer(self.crear(), E.CANCELADO)
        self.assertEqual(pedido.estado, E.CANCELADO)
        self.assertEqual(self.vendibles(), (5, 2))

    def test_cancelar_confirmado_o_pagado_pide_motivo(self):
        pedido = self.recorrer(self.crear(), E.CONFIRMADO)
        with self.assertRaises(MotivoObligatorio):
            services.cambiar_estado(pedido, E.CANCELADO, ADMIN, "  ")
        self.assertEqual(self.vendibles(), (3, 1))

    def test_cancelar_confirmado_devuelve_el_stock(self):
        pedido = self.recorrer(self.crear(), E.CONFIRMADO)
        pedido = services.cambiar_estado(pedido, E.CANCELADO, ADMIN, "Cliente desistió")
        self.assertEqual(pedido.motivo_cancelacion, "Cliente desistió")
        self.assertEqual(self.vendibles(), (5, 2))

    def test_cancelar_pagado_devuelve_el_stock(self):
        pedido = self.recorrer(self.crear(), E.CONFIRMADO, E.PAGADO)
        pedido = services.cambiar_estado(pedido, E.CANCELADO, ADMIN, "Sin entrega posible")
        self.assertEqual(pedido.historial.last().comentario, "Sin entrega posible")
        self.assertEqual(self.vendibles(), (5, 2))

    def test_confirmar_con_reserva_vencida_reserva_de_nuevo(self):
        pedido = self.crear()
        with despues_de_vencer():
            pedido = services.cambiar_estado(pedido, E.CONFIRMADO, ADMIN)
        self.assertEqual(pedido.estado, E.CONFIRMADO)
        self.assertEqual(self.vendibles(), (3, 1))

    def test_confirmar_vencido_sin_stock_da_un_error_claro(self):
        pedido = self.crear()
        with despues_de_vencer():
            inventario.liberar_reservas_vencidas()
            inventario.ajustar_stock(self.esfera.pk, 1, "Rotura")
            with self.assertRaisesMessage(TransicionInvalida, "ya no hay stock suficiente"):
                services.cambiar_estado(pedido, E.CONFIRMADO, ADMIN)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, E.PENDIENTE)


class EstadosSiguientesTests(BasePedidoTests):
    def test_segun_estado_y_metodo_de_entrega(self):
        recojo = self.crear()
        self.assertEqual(services.estados_siguientes(recojo), [E.CONFIRMADO, E.CANCELADO])
        recojo = services.cambiar_estado(recojo, E.CONFIRMADO, ADMIN)
        recojo = services.cambiar_estado(recojo, E.PAGADO, ADMIN)
        self.assertEqual(services.estados_siguientes(recojo), [E.LISTO_PARA_RECOJO, E.CANCELADO])

        envio = self.crear(ENVIO, carrito_=crear_carrito_con((self.esfera, 1)), **DIRECCION)
        envio.estado = E.PAGADO
        self.assertEqual(services.estados_siguientes(envio), [E.ENVIADO, E.CANCELADO])
        envio.estado = E.ENTREGADO
        self.assertEqual(services.estados_siguientes(envio), [])

    def test_requiere_motivo(self):
        pedido = self.crear()
        self.assertFalse(services.requiere_motivo(pedido, E.CANCELADO))
        self.assertFalse(services.requiere_motivo(pedido, E.CONFIRMADO))
        pedido.estado = E.PAGADO
        self.assertTrue(services.requiere_motivo(pedido, E.CANCELADO))

    def test_enlace_al_chat_del_cliente(self):
        self.assertEqual(services.enlace_chat_cliente(self.crear()), "https://wa.me/51987654321")
