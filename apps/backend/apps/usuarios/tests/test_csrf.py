from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.usuarios.tests.test_models import crear_direccion

Usuario = get_user_model()

FRONTEND = "http://localhost:3000"
CSRF = "/api/usuarios/csrf/"
LOGIN = "/api/usuarios/login/"
REGISTRO = "/api/usuarios/registro/"
REFRESH = "/api/usuarios/token/refresh/"
LOGOUT = "/api/usuarios/token/logout/"
YO = "/api/usuarios/yo/"
PERFIL = "/api/usuarios/perfil/"
DIRECCIONES = "/api/usuarios/direcciones/"
CLAVE = "Navidad-2026!"


@override_settings(CSRF_TRUSTED_ORIGINS=[FRONTEND], ALLOWED_HOSTS=["localhost", "testserver"])
class CSRFTests(TestCase):
    """Simula un navegador en el frontend: comprueba CSRF y Origin como en producción."""

    def setUp(self):
        cache.clear()
        self.usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        self.client = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN=FRONTEND)

    def obtener_csrf(self):
        respuesta = self.client.get(CSRF)
        return respuesta.cookies["csrftoken"].value

    def post(self, ruta, datos=None, token=None, metodo="post"):
        cabeceras = {"HTTP_X_CSRFTOKEN": token} if token else {}
        return getattr(self.client, metodo)(ruta, datos or {}, format="json", **cabeceras)

    def iniciar_sesion(self):
        token = self.obtener_csrf()
        respuesta = self.post(LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE}, token)
        self.assertEqual(respuesta.status_code, 200)
        return token

    def assertRechazoCSRF(self, respuesta):
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.json()["error"], "csrf_invalido")

    def test_endpoint_csrf_pone_la_cookie_legible_por_el_frontend(self):
        respuesta = self.client.get(CSRF)
        self.assertEqual(respuesta.status_code, 200)
        cookie = respuesta.cookies["csrftoken"]
        self.assertFalse(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    def test_el_token_del_json_tambien_sirve_como_header(self):
        token_json = self.client.get(CSRF).json()["csrftoken"]
        respuesta = self.post(LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE}, token_json)
        self.assertEqual(respuesta.status_code, 200)

    def test_login_sin_header_csrf_se_rechaza(self):
        self.obtener_csrf()
        respuesta = self.post(LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE})
        self.assertRechazoCSRF(respuesta)
        self.assertNotIn("access", respuesta.cookies)

    def test_login_con_token_que_no_coincide_se_rechaza(self):
        self.obtener_csrf()
        respuesta = self.post(LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE}, "x" * 32)
        self.assertRechazoCSRF(respuesta)

    def test_registro_sin_header_csrf_se_rechaza(self):
        self.obtener_csrf()
        datos = {
            "email": "luis@ejemplo.com",
            "password": CLAVE,
            "first_name": "Luis",
            "last_name": "Rojas",
        }
        self.assertRechazoCSRF(self.post(REGISTRO, datos))
        self.assertFalse(Usuario.objects.filter(email="luis@ejemplo.com").exists())

    def test_post_autenticado_sin_header_csrf_se_rechaza(self):
        self.iniciar_sesion()
        datos = {
            "nombre_destinatario": "Ana",
            "direccion": "Jr. Luna 45",
            "ciudad": "Cusco",
            "departamento": "Cusco",
            "telefono": "999111222",
        }
        self.assertRechazoCSRF(self.post(DIRECCIONES, datos))
        self.assertFalse(self.usuario.direcciones.exists())

    def test_patch_y_delete_autenticados_sin_header_csrf_se_rechazan(self):
        self.iniciar_sesion()
        direccion = crear_direccion(self.usuario)
        self.assertRechazoCSRF(self.post(PERFIL, {"first_name": "Otra"}, metodo="patch"))
        self.assertRechazoCSRF(self.post(f"{DIRECCIONES}{direccion.pk}/", metodo="delete"))
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "")
        self.assertTrue(self.usuario.direcciones.exists())

    def test_refresh_y_logout_sin_header_csrf_se_rechazan(self):
        self.iniciar_sesion()
        self.assertRechazoCSRF(self.post(REFRESH))
        self.assertRechazoCSRF(self.post(LOGOUT))
        self.assertEqual(self.client.get(YO).status_code, 200)

    def test_get_no_necesita_csrf(self):
        self.iniciar_sesion()
        self.assertEqual(self.client.get(YO).status_code, 200)
        self.assertEqual(self.client.get(PERFIL).status_code, 200)

    def test_origen_no_confiable_se_rechaza_aunque_traiga_token(self):
        token = self.obtener_csrf()
        atacante = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN="http://malicioso.example")
        atacante.cookies = self.client.cookies
        respuesta = atacante.post(
            LOGIN,
            {"email": "ana@ejemplo.com", "password": CLAVE},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertRechazoCSRF(respuesta)

    def test_flujo_completo_con_csrf(self):
        token = self.iniciar_sesion()

        self.assertEqual(
            self.post(PERFIL, {"first_name": "Ana"}, token, metodo="patch").status_code, 200
        )
        self.assertEqual(self.post(REFRESH, token=token).status_code, 204)
        self.assertEqual(self.client.get(YO).status_code, 200)
        self.assertEqual(self.post(LOGOUT, token=token).status_code, 204)
        self.assertEqual(self.client.get(YO).status_code, 401)
