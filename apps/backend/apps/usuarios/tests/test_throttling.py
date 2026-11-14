from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

Usuario = get_user_model()

LOGIN = "/api/usuarios/login/"
CLAVE = "clave-segura-1"


class LimiteDeLoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)

    def login(self, email, password="otra-clave", ip="10.0.0.1", **extra):
        return self.client.post(
            LOGIN, {"email": email, "password": password}, format="json", REMOTE_ADDR=ip, **extra
        )

    def test_bloquea_el_sexto_intento_al_mismo_email(self):
        for _ in range(5):
            self.assertEqual(self.login("ana@ejemplo.com").status_code, 401)

        respuesta = self.login("ana@ejemplo.com")

        self.assertEqual(respuesta.status_code, 429)
        self.assertEqual(respuesta.json()["error"], "demasiados_intentos")
        self.assertIn("segundos", respuesta.json()["detalle"])
        self.assertIn("Retry-After", respuesta)

    def test_bloqueado_incluso_con_la_clave_correcta(self):
        for _ in range(5):
            self.login("ana@ejemplo.com")
        respuesta = self.login("ana@ejemplo.com", password=CLAVE)
        self.assertEqual(respuesta.status_code, 429)
        self.assertNotIn("access", respuesta.cookies)

    def test_limite_por_email_aplica_desde_ips_distintas(self):
        for i in range(5):
            self.login("ana@ejemplo.com", ip=f"10.0.0.{i + 1}")
        self.assertEqual(self.login("ana@ejemplo.com", ip="10.0.0.99").status_code, 429)

    def test_limite_por_email_no_distingue_mayusculas(self):
        variantes = [
            "ana@ejemplo.com",
            "ANA@ejemplo.com",
            "Ana@Ejemplo.com",
            "ana@EJEMPLO.com",
            "aNa@ejemplo.com",
        ]
        for i, email in enumerate(variantes):
            self.login(email, ip=f"10.0.0.{i + 1}")
        self.assertEqual(self.login("ANA@EJEMPLO.COM", ip="10.0.0.99").status_code, 429)

    def test_limite_por_ip_aplica_con_emails_distintos(self):
        for i in range(10):
            self.assertEqual(self.login(f"usuario{i}@ejemplo.com").status_code, 401)
        self.assertEqual(self.login("otro@ejemplo.com").status_code, 429)

    def test_otra_ip_y_otro_email_no_quedan_bloqueados(self):
        for i in range(10):
            self.login(f"usuario{i}@ejemplo.com")
        self.assertEqual(
            self.login("ana@ejemplo.com", password=CLAVE, ip="10.0.0.2").status_code, 200
        )

    def test_x_forwarded_for_falso_no_salta_el_limite_por_ip(self):
        for i in range(10):
            self.login(f"usuario{i}@ejemplo.com", HTTP_X_FORWARDED_FOR=f"1.2.3.{i}")
        respuesta = self.login("otro@ejemplo.com", HTTP_X_FORWARDED_FOR="9.9.9.9")
        self.assertEqual(respuesta.status_code, 429)

    def test_cuerpo_sin_email_no_rompe_el_limite(self):
        respuesta = self.client.post(LOGIN, {"email": ["no", "texto"]}, format="json")
        self.assertEqual(respuesta.status_code, 400)
