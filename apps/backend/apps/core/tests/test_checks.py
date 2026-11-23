from django.test import SimpleTestCase, override_settings

from apps.core.checks import revisar_cache_compartida
from config.cache import CACHE_MEMORIA, configurar_caches


class RevisarCacheCompartidaTests(SimpleTestCase):
    @override_settings(CACHES={"default": {"BACKEND": CACHE_MEMORIA}})
    def test_avisa_si_la_cache_esta_en_memoria(self):
        avisos = revisar_cache_compartida(None)
        self.assertEqual([aviso.id for aviso in avisos], ["core.W001"])

    @override_settings(CACHES=configurar_caches("redis://localhost:6380/0"))
    def test_no_avisa_con_redis(self):
        self.assertEqual(revisar_cache_compartida(None), [])
