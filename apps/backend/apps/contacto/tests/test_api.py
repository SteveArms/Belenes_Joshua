from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.contacto.models import MensajeContacto

Usuario = get_user_model()

FRONTEND = "http://localhost:3000"
CSRF = "/api/usuarios/csrf/"
LOGIN = "/api/usuarios/login/"
MENSAJES = "/api/contacto/mensajes/"
CLAVE = "Navidad-2026!"
VALIDO = {
    "nombre": "Ana Quispe",
    "email": "ana@ejemplo.com",
    "telefono": "987 654 321",
    "asunto": "consulta_producto",
    "mensaje": "¿Tienen el pesebre Nro 2 en stock?",
}


@override_settings(CSRF_TRUSTED_ORIGINS=[FRONTEND], ALLOWED_HOSTS=["localhost", "testserver"])
class MensajesApiTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN=FRONTEND)
        self.token = self.client.get(CSRF).cookies["csrftoken"].value

    def enviar(self, datos=None, ip="10.0.0.1", csrf=True):
        cabeceras = {"HTTP_X_CSRFTOKEN": self.token} if csrf else {}
        return self.client.post(
            MENSAJES, datos or VALIDO, format="json", REMOTE_ADDR=ip, **cabeceras
        )

    def test_crea_un_mensaje_valido(self):
        respuesta = self.enviar()

        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        self.assertIn("detalle", respuesta.json())
        mensaje = MensajeContacto.objects.get()
        self.assertEqual(mensaje.nombre, "Ana Quispe")
        self.assertEqual(mensaje.telefono, "987654321")
        self.assertEqual(mensaje.estado, "nuevo")
        self.assertEqual(mensaje.ip, "10.0.0.1")
        self.assertIsNone(mensaje.usuario_id)

    def test_el_telefono_es_opcional(self):
        datos = {**VALIDO}
        del datos["telefono"]
        self.assertEqual(self.enviar(datos).status_code, 201)
        self.assertEqual(MensajeContacto.objects.get().telefono, "")

    def test_guarda_el_usuario_si_tiene_sesion(self):
        usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        self.client.post(
            LOGIN,
            {"email": "ana@ejemplo.com", "password": CLAVE},
            format="json",
            HTTP_X_CSRFTOKEN=self.token,
        )
        self.assertEqual(self.enviar().status_code, 201)
        self.assertEqual(MensajeContacto.objects.get().usuario_id, usuario.pk)

    def test_una_sesion_vencida_no_impide_escribir(self):
        self.client.cookies["access"] = "token-vencido"
        self.assertEqual(self.enviar().status_code, 201)
        self.assertIsNone(MensajeContacto.objects.get().usuario_id)

    def test_datos_invalidos_devuelven_el_error_por_campo(self):
        datos = {
            "nombre": "",
            "email": "no-es-un-email",
            "telefono": "12345",
            "asunto": "reclamo",
            "mensaje": "x" * 2001,
        }
        respuesta = self.enviar(datos)

        self.assertEqual(respuesta.status_code, 400)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["error"], "datos_invalidos")
        self.assertTrue(cuerpo["detalle"])
        self.assertEqual(
            set(cuerpo["campos"]), {"nombre", "email", "telefono", "asunto", "mensaje"}
        )
        self.assertFalse(MensajeContacto.objects.exists())

    def test_faltan_campos_obligatorios(self):
        respuesta = self.enviar({"telefono": ""})
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.json()["campos"]), {"nombre", "email", "asunto", "mensaje"})

    def test_el_campo_trampa_responde_201_sin_guardar(self):
        respuesta = self.enviar({**VALIDO, "sitio_web": "https://spam.example"})

        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json(), self.enviar().json())
        self.assertEqual(MensajeContacto.objects.count(), 1)

    def test_exige_csrf(self):
        respuesta = self.enviar(csrf=False)
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.json()["error"], "csrf_invalido")
        self.assertFalse(MensajeContacto.objects.exists())

    def test_limite_de_tres_mensajes_por_ip_cada_hora(self):
        for _ in range(3):
            self.assertEqual(self.enviar().status_code, 201)

        respuesta = self.enviar()

        self.assertEqual(respuesta.status_code, 429)
        self.assertEqual(respuesta.json()["error"], "demasiados_mensajes")
        self.assertEqual(
            respuesta.json()["detalle"],
            "Ya nos enviaste varios mensajes. Vuelve a intentarlo en 60 minutos.",
        )
        self.assertIn("Retry-After", respuesta)
        self.assertEqual(MensajeContacto.objects.count(), 3)
        self.assertEqual(self.enviar(ip="10.0.0.2").status_code, 201)

    def test_solo_acepta_post(self):
        self.assertEqual(self.client.get(MENSAJES).status_code, 405)
