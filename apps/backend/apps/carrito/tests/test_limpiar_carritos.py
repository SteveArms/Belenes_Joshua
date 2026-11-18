from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from apps.carrito.models import Carrito, EstadoCarrito
from apps.carrito.tests.fabricas import crear_carrito, crear_item


def con_antiguedad(carrito, dias):
    Carrito.objects.filter(pk=carrito.pk).update(
        fecha_actualizacion=timezone.now() - timedelta(days=dias)
    )
    return carrito


class LimpiarCarritosAbandonadosTests(TestCase):
    def setUp(self):
        self.reciente = con_antiguedad(crear_carrito(), 29)
        self.inactivo = con_antiguedad(crear_carrito(), 31)
        self.viejo = con_antiguedad(crear_carrito(), 61)
        crear_item(self.viejo, 1)
        self.viejo_abandonado = con_antiguedad(crear_carrito(estado=EstadoCarrito.ABANDONADO), 70)
        self.de_usuario = con_antiguedad(crear_carrito(usuario_id=7), 90)

    def ejecutar(self, *args):
        salida = StringIO()
        call_command("limpiar_carritos_abandonados", *args, stdout=salida)
        return salida.getvalue()

    def estado(self, carrito):
        return Carrito.objects.filter(pk=carrito.pk).values_list("estado", flat=True).first()

    def test_marca_los_inactivos_y_borra_los_viejos(self):
        salida = self.ejecutar()

        self.assertIn("como abandonados: 1. Borrados: 2.", salida)
        self.assertEqual(self.estado(self.reciente), EstadoCarrito.ACTIVO)
        self.assertEqual(self.estado(self.inactivo), EstadoCarrito.ABANDONADO)
        self.assertIsNone(self.estado(self.viejo))
        self.assertIsNone(self.estado(self.viejo_abandonado))
        self.assertEqual(self.estado(self.de_usuario), EstadoCarrito.ACTIVO)

    def test_marcar_no_reinicia_el_plazo_de_borrado(self):
        self.ejecutar()
        antes = Carrito.objects.get(pk=self.inactivo.pk).fecha_actualizacion
        self.assertLess(antes, timezone.now() - timedelta(days=30))

    def test_simular_no_cambia_nada(self):
        salida = self.ejecutar("--simular")

        self.assertIn("[Simulación]", salida)
        self.assertIn("se marcarían como abandonados: 1. Se borrarían: 2.", salida)
        self.assertEqual(Carrito.objects.count(), 5)
        self.assertEqual(self.estado(self.inactivo), EstadoCarrito.ACTIVO)
