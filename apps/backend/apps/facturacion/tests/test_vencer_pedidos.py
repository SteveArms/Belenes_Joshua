from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.utils import timezone

from apps.facturacion import services
from apps.facturacion.models import EstadoPedido
from apps.facturacion.tests.test_cambiar_estado import despues_de_vencer
from apps.facturacion.tests.test_crear_pedido import BasePedidoTests
from apps.inventario import services as inventario


class VencerPedidosTests(BasePedidoTests):
    def ejecutar(self, *argumentos):
        salida = StringIO()
        with despues_de_vencer():
            call_command("vencer_pedidos", *argumentos, stdout=salida)
        return salida.getvalue()

    def test_marca_los_vencidos_y_devuelve_el_stock(self):
        pedido = self.crear()
        salida = self.ejecutar()

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, EstadoPedido.VENCIDO)
        self.assertEqual(self.vendibles(), (5, 2))
        self.assertIn(pedido.codigo, salida)
        self.assertEqual(
            pedido.historial.values_list("estado_anterior", "estado_nuevo").last(),
            (EstadoPedido.PENDIENTE, EstadoPedido.VENCIDO),
        )

    def test_no_toca_los_vigentes_ni_los_confirmados(self):
        pedido = self.crear()
        self.assertEqual(services.vencer_pedidos().cantidad, 0)
        services.cambiar_estado(pedido, EstadoPedido.CONFIRMADO, usuario_id=1)
        self.ejecutar()
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, EstadoPedido.CONFIRMADO)

    def test_si_inventario_ya_libero_la_reserva_igual_lo_vence(self):
        pedido = self.crear()
        with despues_de_vencer():
            inventario.liberar_reservas_vencidas()
        self.ejecutar()

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, EstadoPedido.VENCIDO)
        self.assertEqual(self.vendibles(), (5, 2))

    def test_simular_no_cambia_nada(self):
        pedido = self.crear()
        salida = self.ejecutar("--simular")

        self.assertIn("[Simulación]", salida)
        self.assertIn(pedido.codigo, salida)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, EstadoPedido.PENDIENTE)
        self.assertEqual(self.vendibles(), (3, 1))

    def test_acepta_la_hora_de_referencia(self):
        self.crear()
        resultado = services.vencer_pedidos(ahora=timezone.now() + timedelta(hours=49))
        self.assertEqual(resultado.cantidad, 1)
