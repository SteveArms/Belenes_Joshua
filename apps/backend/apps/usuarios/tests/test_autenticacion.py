from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.usuarios import services
from apps.usuarios.exceptions import CredencialesInvalidas, SesionInvalida

Usuario = get_user_model()

LOGIN = "/api/usuarios/login/"
REFRESH = "/api/usuarios/token/refresh/"
LOGOUT = "/api/usuarios/token/logout/"
YO = "/api/usuarios/yo/"
CLAVE = "clave-segura-1"


class ServiciosAutenticacionTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)

    def test_autenticar_usuario_correcto(self):
        self.assertEqual(services.autenticar_usuario("ANA@ejemplo.com", CLAVE), self.usuario)

    def test_autenticar_falla_igual_con_clave_incorrecta_email_inexistente_o_inactivo(self):
        inactivo = Usuario.objects.create_user(email="inactivo@ejemplo.com", password=CLAVE)
        inactivo.is_active = False
        inactivo.save()
        casos = [
            ("ana@ejemplo.com", "otra-clave"),
            ("nadie@ejemplo.com", CLAVE),
            ("inactivo@ejemplo.com", CLAVE),
        ]
        for email, clave in casos:
            with self.subTest(email=email), self.assertRaises(CredencialesInvalidas):
                services.autenticar_usuario(email, clave)

    def test_generar_tokens_devuelve_access_y_refresh_del_usuario(self):
        tokens = services.generar_tokens(self.usuario)
        self.assertEqual(AccessToken(tokens["access"])["user_id"], str(self.usuario.pk))
        self.assertEqual(RefreshToken(tokens["refresh"])["user_id"], str(self.usuario.pk))
        self.usuario.refresh_from_db()
        self.assertIsNotNone(self.usuario.last_login)

    def test_rotar_tokens_invalida_el_refresh_anterior(self):
        tokens = services.generar_tokens(self.usuario)
        nuevos = services.rotar_tokens(tokens["refresh"])
        self.assertNotEqual(nuevos["refresh"], tokens["refresh"])
        with self.assertRaises(SesionInvalida):
            services.rotar_tokens(tokens["refresh"])

    def test_rotar_tokens_rechaza_vacio_o_basura(self):
        for valor in (None, "", "no-es-un-token"):
            with self.subTest(valor=valor), self.assertRaises(SesionInvalida):
                services.rotar_tokens(valor)

    def test_rotar_tokens_rechaza_usuario_inactivo(self):
        tokens = services.generar_tokens(self.usuario)
        self.usuario.is_active = False
        self.usuario.save()
        with self.assertRaises(SesionInvalida):
            services.rotar_tokens(tokens["refresh"])

    def test_revocar_refresh_lo_manda_a_la_blacklist(self):
        tokens = services.generar_tokens(self.usuario)
        services.revocar_refresh(tokens["refresh"])
        self.assertEqual(BlacklistedToken.objects.count(), 1)
        with self.assertRaises(SesionInvalida):
            services.rotar_tokens(tokens["refresh"])

    def test_revocar_refresh_ignora_tokens_invalidos(self):
        services.revocar_refresh(None)
        services.revocar_refresh("no-es-un-token")
        self.assertEqual(BlacklistedToken.objects.count(), 0)


class EndpointsAutenticacionTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user(
            email="ana@ejemplo.com", password=CLAVE, first_name="Ana"
        )

    def login(self, email="ana@ejemplo.com", password=CLAVE):
        return self.client.post(LOGIN, {"email": email, "password": password}, format="json")

    def test_login_pone_cookies_y_devuelve_solo_el_usuario(self):
        respuesta = self.login()

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["email"], "ana@ejemplo.com")
        self.assertNotIn("access", respuesta.json())
        self.assertNotIn("refresh", respuesta.json())
        self.assertNotIn("password", respuesta.json())

        access = respuesta.cookies["access"]
        refresh = respuesta.cookies["refresh"]
        self.assertTrue(access["httponly"])
        self.assertTrue(refresh["httponly"])
        self.assertEqual(access["samesite"], "Lax")
        self.assertEqual(access["path"], "/")
        self.assertEqual(refresh["path"], "/api/usuarios/token/")
        self.assertEqual(access["max-age"], 15 * 60)
        self.assertEqual(refresh["max-age"], 7 * 24 * 60 * 60)
        self.assertEqual(access["secure"], "")

        sesion = respuesta.cookies["sesion"]
        self.assertEqual(sesion.value, "1")
        self.assertTrue(sesion["httponly"])
        self.assertEqual(sesion["path"], "/")
        self.assertEqual(sesion["max-age"], 7 * 24 * 60 * 60)

    @override_settings(
        AUTH_COOKIES={
            "ACCESS_NOMBRE": "access",
            "ACCESS_PATH": "/",
            "REFRESH_NOMBRE": "refresh",
            "REFRESH_PATH": "/api/usuarios/token/",
            "SESION_NOMBRE": "sesion",
            "SESION_PATH": "/",
            "HTTPONLY": True,
            "SAMESITE": "Lax",
            "SECURE": True,
        }
    )
    def test_cookies_secure_fuera_de_desarrollo(self):
        respuesta = self.login()
        self.assertTrue(respuesta.cookies["access"]["secure"])
        self.assertTrue(respuesta.cookies["refresh"]["secure"])

    def test_login_con_credenciales_invalidas_no_revela_si_el_email_existe(self):
        clave_mal = self.login(password="otra-clave")
        email_inexistente = self.login(email="nadie@ejemplo.com")

        for respuesta in (clave_mal, email_inexistente):
            self.assertEqual(respuesta.status_code, 401)
            self.assertEqual(respuesta.json()["error"], "credenciales_invalidas")
            self.assertNotIn("access", respuesta.cookies)
        self.assertEqual(clave_mal.json(), email_inexistente.json())

    def test_login_con_datos_invalidos(self):
        respuesta = self.client.post(LOGIN, {"email": "no-es-email"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["error"], "datos_invalidos")
        self.assertIn("detalle", cuerpo)
        self.assertIn("password", cuerpo["campos"])

    def test_login_funciona_con_cookie_access_caducada(self):
        self.client.cookies["access"] = "token-caducado"
        self.assertEqual(self.login().status_code, 200)

    def test_yo_devuelve_el_usuario_autenticado(self):
        self.login()
        respuesta = self.client.get(YO)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["email"], "ana@ejemplo.com")
        self.assertEqual(respuesta.json()["first_name"], "Ana")

    def test_yo_sin_autenticar_devuelve_401(self):
        respuesta = self.client.get(YO)
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(respuesta.json()["error"], "no_autenticado")
        self.assertIn("detalle", respuesta.json())

    def test_yo_ignora_el_header_authorization(self):
        tokens = services.generar_tokens(self.usuario)
        respuesta = self.client.get(YO, HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        self.assertEqual(respuesta.status_code, 401)

    def test_yo_con_access_invalido_devuelve_401_token_invalido(self):
        self.client.cookies["access"] = "no-es-un-token"
        respuesta = self.client.get(YO)
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(respuesta.json()["error"], "token_invalido")

    def test_yo_con_access_expirado_devuelve_401(self):
        access = AccessToken.for_user(self.usuario)
        access.set_exp(lifetime=-timedelta(seconds=1))
        self.client.cookies["access"] = str(access)
        self.assertEqual(self.client.get(YO).status_code, 401)

    def test_refresh_rota_los_tokens_y_actualiza_las_cookies(self):
        login = self.login()
        refresh_viejo = login.cookies["refresh"].value

        respuesta = self.client.post(REFRESH)

        self.assertEqual(respuesta.status_code, 204)
        self.assertNotEqual(respuesta.cookies["refresh"].value, refresh_viejo)
        self.assertEqual(respuesta.cookies["refresh"]["path"], "/api/usuarios/token/")
        self.assertIn("access", respuesta.cookies)
        self.assertEqual(self.client.get(YO).status_code, 200)
        jti_viejo = RefreshToken(refresh_viejo, verify=False)["jti"]
        self.assertTrue(BlacklistedToken.objects.filter(token__jti=jti_viejo).exists())

    def test_refresh_reutilizado_es_rechazado_y_borra_las_cookies(self):
        refresh_viejo = self.login().cookies["refresh"].value
        self.client.post(REFRESH)

        self.client.cookies["refresh"] = refresh_viejo
        respuesta = self.client.post(REFRESH)

        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(respuesta.json()["error"], "sesion_invalida")
        self.assertEqual(respuesta.cookies["access"].value, "")
        self.assertEqual(respuesta.cookies["refresh"].value, "")
        self.assertEqual(respuesta.cookies["sesion"].value, "")

    def test_refresh_sin_cookie_devuelve_401(self):
        respuesta = self.client.post(REFRESH)
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(respuesta.json()["error"], "sesion_invalida")

    def test_logout_revoca_el_refresh_y_borra_las_cookies(self):
        refresh = self.login().cookies["refresh"].value

        respuesta = self.client.post(LOGOUT)

        self.assertEqual(respuesta.status_code, 204)
        self.assertEqual(respuesta.cookies["access"].value, "")
        self.assertEqual(respuesta.cookies["refresh"].value, "")
        self.assertEqual(respuesta.cookies["sesion"].value, "")
        self.assertEqual(respuesta.cookies["refresh"]["path"], "/api/usuarios/token/")
        self.assertEqual(self.client.get(YO).status_code, 401)

        self.client.cookies["refresh"] = refresh
        self.assertEqual(self.client.post(REFRESH).status_code, 401)

    def test_logout_sin_sesion_responde_204(self):
        self.assertEqual(self.client.post(LOGOUT).status_code, 204)

    def test_endpoints_solo_aceptan_su_metodo(self):
        for ruta in (LOGIN, REFRESH, LOGOUT):
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 405)
                self.assertEqual(respuesta.json()["error"], "metodo_no_permitido")


@override_settings(CORS_ALLOWED_ORIGINS=["http://localhost:3000"])
class CorsTests(TestCase):
    def test_cors_permite_credenciales_solo_al_frontend(self):
        permitido = self.client.get(YO, HTTP_ORIGIN="http://localhost:3000")
        self.assertEqual(permitido["Access-Control-Allow-Origin"], "http://localhost:3000")
        self.assertEqual(permitido["Access-Control-Allow-Credentials"], "true")

        ajeno = self.client.get(YO, HTTP_ORIGIN="http://malicioso.example")
        self.assertNotIn("Access-Control-Allow-Origin", ajeno)
