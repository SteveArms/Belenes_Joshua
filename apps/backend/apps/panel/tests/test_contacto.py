from django.test import TestCase

from apps.auditoria.models import RegistroAuditoria
from apps.contacto import services as contacto
from apps.contacto.models import EstadoMensaje
from apps.panel.tests.utilidades import cliente_api, crear_personal

MENSAJES = "/api/panel/contacto/"


def crear_mensaje(nombre="Ana Quispe", email="ana@correo.pe", asunto="pedido", **extra):
    datos = {"nombre": nombre, "email": email, "asunto": asunto, "mensaje": "Hola", **extra}
    return contacto.crear_mensaje(datos)


class ListadoDeMensajesTests(TestCase):
    def setUp(self):
        self.ana = crear_mensaje()
        self.luis = crear_mensaje("Luis Rojas", "luis@correo.pe", "envios")
        self.rosa = crear_mensaje("Rosa Mamani", "rosa@correo.pe", "pedido")
        contacto.cambiar_estado(self.rosa, EstadoMensaje.ARCHIVADO, None)
        self.api = cliente_api(crear_personal("pedidos"))

    def ids(self, respuesta):
        return [mensaje["id"] for mensaje in respuesta.json()["results"]]

    def test_conteos_por_estado_y_paginacion(self):
        cuerpo = self.api.get(MENSAJES).json()
        self.assertEqual(cuerpo["count"], 3)
        self.assertIn("total_paginas", cuerpo)
        self.assertEqual(cuerpo["conteos"]["todos"], 3)
        self.assertEqual(cuerpo["conteos"]["nuevo"], 2)
        self.assertEqual(cuerpo["conteos"]["archivado"], 1)
        self.assertEqual(cuerpo["conteos"]["respondido"], 0)

    def test_filtros_por_estado_y_asunto(self):
        self.assertEqual(self.ids(self.api.get(MENSAJES, {"estado": "archivado"})), [self.rosa.pk])
        self.assertEqual(self.ids(self.api.get(MENSAJES, {"asunto": "envios"})), [self.luis.pk])
        conteos = self.api.get(MENSAJES, {"estado": "archivado"}).json()["conteos"]
        self.assertEqual(conteos["todos"], 3)

    def test_busqueda_por_nombre_o_email(self):
        self.assertEqual(self.ids(self.api.get(MENSAJES, {"q": "rojas"})), [self.luis.pk])
        self.assertEqual(self.ids(self.api.get(MENSAJES, {"q": "rosa@"})), [self.rosa.pk])
        self.assertEqual(self.api.get(MENSAJES, {"q": "rojas"}).json()["conteos"]["todos"], 1)

    def test_filtro_invalido(self):
        respuesta = self.api.get(MENSAJES, {"estado": "borrado"})
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.json()["error"], "datos_invalidos")

    def test_extracto_recortado(self):
        largo = crear_mensaje(mensaje="palabra " * 100)
        fila = next(m for m in self.api.get(MENSAJES).json()["results"] if m["id"] == largo.pk)
        self.assertLessEqual(len(fila["extracto"]), 140)
        self.assertTrue(fila["extracto"].endswith("…"))

    def test_resumen_con_los_nuevos(self):
        self.assertEqual(self.api.get(f"{MENSAJES}resumen/").json(), {"nuevos": 2})


class DetalleYEstadoTests(TestCase):
    def setUp(self):
        self.mensaje = crear_mensaje(telefono="987654321")
        self.encargado = crear_personal("pedidos")
        self.api = cliente_api(self.encargado)
        self.url = f"{MENSAJES}{self.mensaje.pk}/"

    def test_ver_el_detalle_no_cambia_el_estado(self):
        cuerpo = self.api.get(self.url).json()
        self.assertEqual(cuerpo["estado"], "nuevo")
        self.assertEqual(cuerpo["enlace_whatsapp"], "https://wa.me/51987654321")
        self.assertIsNone(cuerpo["atendido_por"])
        self.assertFalse(RegistroAuditoria.objects.exists())

    def test_abrir_un_mensaje_nuevo_lo_pasa_a_en_atencion(self):
        cuerpo = self.api.post(f"{self.url}abrir/").json()

        self.assertEqual(cuerpo["estado"], "en_atencion")
        self.assertEqual(cuerpo["atendido_por"], self.encargado.email)
        registro = RegistroAuditoria.objects.get()
        self.assertEqual(registro.modulo, "contacto")
        self.assertEqual(registro.datos_antes, {"estado": "nuevo"})
        self.assertEqual(registro.usuario_id, self.encargado.pk)

    def test_abrir_un_mensaje_ya_atendido_no_lo_cambia(self):
        contacto.cambiar_estado(self.mensaje, EstadoMensaje.RESPONDIDO, None)
        RegistroAuditoria.objects.all().delete()

        cuerpo = self.api.post(f"{self.url}abrir/").json()

        self.assertEqual(cuerpo["estado"], "respondido")
        self.assertFalse(RegistroAuditoria.objects.exists())

    def test_abrir_dos_veces_solo_registra_un_cambio(self):
        self.api.post(f"{self.url}abrir/")
        self.api.post(f"{self.url}abrir/")
        self.assertEqual(RegistroAuditoria.objects.count(), 1)

    def test_cambiar_estado_con_nota_interna(self):
        respuesta = self.api.post(
            f"{self.url}estado/",
            {"estado": "respondido", "nota_interna": "Le escribí por WhatsApp."},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["estado"], "respondido")
        self.assertEqual(respuesta.json()["nota_interna"], "Le escribí por WhatsApp.")
        registro = RegistroAuditoria.objects.get()
        self.assertEqual(registro.datos_despues["estado"], "respondido")

    def test_estado_invalido(self):
        respuesta = self.api.post(f"{self.url}estado/", {"estado": "borrado"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.json()["campos"]), {"estado"})

    def test_mensaje_inexistente(self):
        self.assertEqual(self.api.get(f"{MENSAJES}9999/").status_code, 404)
        self.assertEqual(self.api.post(f"{MENSAJES}9999/abrir/").status_code, 404)

    def test_sin_telefono_no_hay_enlace_de_whatsapp(self):
        otro = crear_mensaje(email="sin@correo.pe")
        self.assertIsNone(self.api.get(f"{MENSAJES}{otro.pk}/").json()["enlace_whatsapp"])


class MetricaDeMensajesTests(TestCase):
    def test_el_inicio_cuenta_los_mensajes_nuevos(self):
        crear_mensaje()
        crear_mensaje(email="otro@correo.pe")
        metricas = cliente_api(crear_personal("administrador")).get("/api/panel/metricas/").json()
        self.assertEqual(metricas["contacto"], {"nuevos": 2})
