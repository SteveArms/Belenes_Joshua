from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase

from apps.facturacion.models import ConfiguracionTienda
from apps.facturacion.services import obtener_configuracion


class ObtenerConfiguracionTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_usa_la_cache(self):
        obtener_configuracion()
        with self.assertNumQueries(0):
            self.assertEqual(obtener_configuracion().horas_reserva, 48)

    def test_guardar_limpia_la_cache(self):
        obtener_configuracion()
        configuracion = ConfiguracionTienda.objects.get()
        configuracion.costo_envio_domicilio = Decimal("25.00")
        configuracion.save()
        self.assertEqual(obtener_configuracion().costo_envio_domicilio, Decimal("25.00"))

    def test_la_crea_si_no_existe(self):
        ConfiguracionTienda.objects.all().delete()
        self.assertEqual(obtener_configuracion().pk, 1)
