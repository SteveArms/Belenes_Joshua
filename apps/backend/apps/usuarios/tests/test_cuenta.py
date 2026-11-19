from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.usuarios import services
from apps.usuarios.exceptions import PasswordActualIncorrecta

Usuario = get_user_model()

REGISTRO = "/api/usuarios/registro/"
LOGIN = "/api/usuarios/login/"
REFRESH = "/api/usuarios/token/refresh/"
YO = "/api/usuarios/yo/"
PERFIL = "/api/usuarios/perfil/"
CAMBIAR_PASSWORD = "/api/usuarios/cambiar-password/"
CLAVE = "Navidad-2026!"
DATOS_REGISTRO = {
    "email": "Ana@Ejemplo.com",
    "password": CLAVE,
    "first_name": "Ana",
    "last_name": "Pérez",
}


class RegistroTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def registrar(self, **cambios):
        return self.client.post(REGISTRO, {**DATOS_REGISTRO, **cambios}, format="json")

    def test_registro_crea_el_usuario_y_deja_la_sesion_iniciada(self):
        respuesta = self.registrar()

        self.assertEqual(respuesta.status_code, 201)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["email"], "ana@ejemplo.com")
        self.assertEqual(cuerpo["first_name"], "Ana")
        self.assertEqual(cuerpo["last_name"], "Pérez")
        self.assertNotIn("password", cuerpo)
        self.assertNotIn("access", cuerpo)
        self.assertTrue(respuesta.cookies["access"]["httponly"])
        self.assertEqual(respuesta.cookies["refresh"]["path"], "/api/usuarios/token/")
        self.assertEqual(self.client.get(YO).json()["email"], "ana@ejemplo.com")

        usuario = Usuario.objects.get(email="ana@ejemplo.com")
        self.assertTrue(usuario.check_password(CLAVE))
        self.assertFalse(usuario.is_staff)

    def test_registro_con_celular_opcional(self):
        respuesta = self.registrar(telefono="+51 987 654 321")
        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        self.assertEqual(respuesta.json()["telefono"], "987654321")

        respuesta = self.registrar(email="luis@ejemplo.com", telefono="")
        self.assertEqual(respuesta.json()["telefono"], "")

    def test_registro_rechaza_un_celular_invalido(self):
        respuesta = self.registrar(telefono="812345678")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("9 dígitos", respuesta.json()["campos"]["telefono"][0])
        self.assertFalse(Usuario.objects.exists())

    def test_registro_rechaza_email_repetido_sin_importar_mayusculas(self):
        Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        respuesta = self.registrar(email="ANA@ejemplo.com")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.json()["error"], "datos_invalidos")
        self.assertIn("email", respuesta.json()["campos"])
        self.assertNotIn("access", respuesta.cookies)

    def test_registro_valida_la_password_con_los_validadores_de_django(self):
        casos = {
            "corta": "abc",
            "comun": "password",
            "numerica": "12345678901",
            "parecida_al_email": "ana@ejemplo",
        }
        for caso, clave in casos.items():
            with self.subTest(caso=caso):
                respuesta = self.registrar(password=clave)
                self.assertEqual(respuesta.status_code, 400)
                self.assertIn("password", respuesta.json()["campos"])
        self.assertFalse(Usuario.objects.exists())

    def test_registro_exige_todos_los_campos(self):
        respuesta = self.client.post(REGISTRO, {}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(
            set(respuesta.json()["campos"]), {"email", "password", "first_name", "last_name"}
        )

    def test_registro_ignora_campos_de_permisos(self):
        self.registrar(is_staff=True, is_superuser=True)
        usuario = Usuario.objects.get(email="ana@ejemplo.com")
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_registro_tiene_limite_por_ip(self):
        for i in range(10):
            self.registrar(email=f"usuario{i}@ejemplo.com")
        respuesta = self.registrar(email="otro@ejemplo.com")
        self.assertEqual(respuesta.status_code, 429)
        self.assertEqual(respuesta.json()["error"], "demasiados_intentos")


class PerfilTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user(
            email="ana@ejemplo.com", password=CLAVE, first_name="Ana", last_name="Pérez"
        )
        self.client.post(LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE}, format="json")

    def test_ver_perfil(self):
        respuesta = self.client.get(PERFIL)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["first_name"], "Ana")
        self.assertEqual(respuesta.json()["telefono"], "")

    def test_editar_nombre_apellido_y_telefono(self):
        respuesta = self.client.patch(
            PERFIL,
            {"first_name": "Ana María", "last_name": "Gómez", "telefono": "+51 999 888 777"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "Ana María")
        self.assertEqual(self.usuario.last_name, "Gómez")
        self.assertEqual(self.usuario.telefono, "+51 999 888 777")

    def test_patch_parcial_solo_cambia_lo_enviado(self):
        self.client.patch(PERFIL, {"telefono": "999888777"}, format="json")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "Ana")
        self.assertEqual(self.usuario.telefono, "999888777")

    def test_el_email_no_se_edita(self):
        respuesta = self.client.patch(PERFIL, {"email": "otro@ejemplo.com"}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.email, "ana@ejemplo.com")

    def test_rechaza_telefono_invalido_y_nombre_vacio(self):
        for datos in ({"telefono": "llámame"}, {"first_name": ""}):
            with self.subTest(datos=datos):
                respuesta = self.client.patch(PERFIL, datos, format="json")
                self.assertEqual(respuesta.status_code, 400)
                self.assertIn(next(iter(datos)), respuesta.json()["campos"])

    def test_put_no_esta_permitido(self):
        self.assertEqual(self.client.put(PERFIL, {}, format="json").status_code, 405)

    def test_perfil_sin_sesion_devuelve_401(self):
        self.assertEqual(APIClient().get(PERFIL).status_code, 401)
        self.assertEqual(APIClient().patch(PERFIL, {}, format="json").status_code, 401)


class CambiarPasswordTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        login = self.client.post(
            LOGIN, {"email": "ana@ejemplo.com", "password": CLAVE}, format="json"
        )
        self.refresh_anterior = login.cookies["refresh"].value

    def cambiar(self, actual=CLAVE, nueva="Arbolito-2027!"):
        return self.client.post(
            CAMBIAR_PASSWORD, {"password_actual": actual, "password_nueva": nueva}, format="json"
        )

    def test_cambia_la_password_y_mantiene_la_sesion(self):
        respuesta = self.cambiar()

        self.assertEqual(respuesta.status_code, 204)
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("Arbolito-2027!"))
        self.assertIn("access", respuesta.cookies)
        self.assertEqual(self.client.get(YO).status_code, 200)
        self.assertEqual(self.client.post(REFRESH).status_code, 204)

    def test_invalida_los_refresh_anteriores(self):
        otro_dispositivo = services.generar_tokens(self.usuario)["refresh"]
        self.cambiar()

        for refresh in (self.refresh_anterior, otro_dispositivo):
            cliente = APIClient()
            cliente.cookies["refresh"] = refresh
            self.assertEqual(cliente.post(REFRESH).status_code, 401)

    def test_rechaza_password_actual_incorrecta(self):
        respuesta = self.cambiar(actual="otra-clave")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.json()["error"], "password_actual_incorrecta")
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(CLAVE))

    def test_valida_la_password_nueva(self):
        respuesta = self.cambiar(nueva="123")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("password_nueva", respuesta.json()["campos"])
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(CLAVE))

    def test_tiene_limite_de_intentos(self):
        for _ in range(5):
            self.cambiar(actual="otra-clave")
        self.assertEqual(self.cambiar().status_code, 429)

    def test_sin_sesion_devuelve_401(self):
        respuesta = APIClient().post(
            CAMBIAR_PASSWORD,
            {"password_actual": CLAVE, "password_nueva": "Arbolito-2027!"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 401)


class ServiciosCuentaTests(TestCase):
    def test_cambiar_password_con_actual_incorrecta_no_revoca_nada(self):
        usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        refresh = services.generar_tokens(usuario)["refresh"]
        with self.assertRaises(PasswordActualIncorrecta):
            services.cambiar_password(usuario, "otra-clave", "Arbolito-2027!")
        self.assertIn("refresh", services.rotar_tokens(refresh))

    def test_actualizar_perfil_ignora_campos_no_permitidos(self):
        usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        services.actualizar_perfil(
            usuario, {"email": "x@ejemplo.com", "is_staff": True, "telefono": "999"}
        )
        usuario.refresh_from_db()
        self.assertEqual(usuario.email, "ana@ejemplo.com")
        self.assertFalse(usuario.is_staff)
        self.assertEqual(usuario.telefono, "999")
