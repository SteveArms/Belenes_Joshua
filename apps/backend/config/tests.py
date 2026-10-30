from unittest import mock

from django.db import DatabaseError
from django.test import TestCase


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
