from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.auditoria.models import RegistroAuditoria
from apps.usuarios import services

Usuario = get_user_model()
LOGIN = "/api/usuarios/login/"
CLAVE = "Clave-segura-1"


class LoginDelPersonalTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        Usuario.objects.create_user(email="cliente@ejemplo.com", password=CLAVE)
        self.personal = Usuario.objects.create_user(email="admin@ejemplo.com", password=CLAVE)
        services.asignar_rol("admin@ejemplo.com", "administrador")

    def login(self, email, password=CLAVE, ip="10.0.0.1"):
        datos = {"email": email, "password": password}
        return self.client.post(LOGIN, datos, format="json", REMOTE_ADDR=ip)

    def test_login_del_personal_queda_en_auditoria(self):
        self.assertEqual(self.login("admin@ejemplo.com", ip="203.0.113.7").status_code, 200)
        registro = RegistroAuditoria.objects.get()
        self.assertEqual(registro.accion, "inicio_sesion")
        self.assertEqual(registro.modulo, "usuarios")
        self.assertEqual(registro.usuario_id, self.personal.pk)
        self.assertEqual(registro.objeto_id, str(self.personal.pk))
        self.assertEqual(registro.ip, "203.0.113.7")

    def test_login_de_un_cliente_no_se_audita(self):
        self.assertEqual(self.login("cliente@ejemplo.com").status_code, 200)
        self.assertFalse(RegistroAuditoria.objects.exists())

    def test_login_fallido_no_crea_registro(self):
        self.assertEqual(self.login("admin@ejemplo.com", password="mala").status_code, 401)
        self.assertFalse(RegistroAuditoria.objects.exists())

    def test_personal_bloqueado_al_cuarto_intento_por_minuto(self):
        for i in range(3):
            self.login("admin@ejemplo.com", password="mala", ip=f"10.0.0.{i + 1}")
        respuesta = self.login("ADMIN@ejemplo.com", ip="10.0.0.9")
        self.assertEqual(respuesta.status_code, 429)
        self.assertEqual(respuesta.json()["error"], "demasiados_intentos")

    def test_cliente_mantiene_su_limite_normal(self):
        for _ in range(4):
            self.assertEqual(self.login("cliente@ejemplo.com", password="mala").status_code, 401)
        self.assertEqual(self.login("cliente@ejemplo.com").status_code, 200)
