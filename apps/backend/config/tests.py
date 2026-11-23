from unittest import mock

from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase

from config.cache import CACHE_MEMORIA, CACHE_REDIS, SEGUNDOS_ESPERA_REDIS, configurar_caches


class HealthTests(TestCase):
    def test_health_responde_ok_con_base_de_datos(self):
        respuesta = self.client.get("/api/health/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {"estado": "ok"})

    def test_health_devuelve_503_si_la_base_de_datos_falla(self):
        with mock.patch("config.views.connection.cursor", side_effect=DatabaseError):
            respuesta = self.client.get("/api/health/")
        self.assertEqual(respuesta.status_code, 503)
        self.assertEqual(respuesta.json()["error"], "base_de_datos_no_disponible")

    def test_health_solo_acepta_get(self):
        self.assertEqual(self.client.post("/api/health/").status_code, 405)


class ConfigurarCachesTests(SimpleTestCase):
    def test_sin_redis_url_usa_la_memoria_del_proceso(self):
        self.assertEqual(configurar_caches("")["default"]["BACKEND"], CACHE_MEMORIA)

    def test_con_redis_url_usa_redis_con_prefijo_y_tiempos_de_espera(self):
        cache = configurar_caches("redis://localhost:6380/0")["default"]
        self.assertEqual(cache["BACKEND"], CACHE_REDIS)
        self.assertEqual(cache["LOCATION"], "redis://localhost:6380/0")
        self.assertEqual(cache["KEY_PREFIX"], "belenes")
        self.assertEqual(cache["OPTIONS"]["socket_connect_timeout"], SEGUNDOS_ESPERA_REDIS)
        self.assertEqual(cache["OPTIONS"]["socket_timeout"], SEGUNDOS_ESPERA_REDIS)
