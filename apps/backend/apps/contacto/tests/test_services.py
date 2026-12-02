from smtplib import SMTPException
from unittest import mock

from django.core import mail
from django.test import TestCase, override_settings

from apps.auditoria.models import RegistroAuditoria
from apps.contacto import services
from apps.contacto.excepciones import DatosMensajeInvalidos, EstadoInvalido
from apps.contacto.models import EstadoMensaje, MensajeContacto

DATOS = {
    "nombre": "  Ana Quispe ",
    "email": "ana@ejemplo.com",
    "telefono": "",
    "asunto": "pedido",
    "mensaje": "Quiero saber cuándo llega mi pedido.",
}
CON_CORREO = {"EMAIL_HOST": "smtp.ejemplo.com", "EMAIL_AVISOS_CONTACTO": ["tienda@ejemplo.com"]}


class CrearMensajeTests(TestCase):
    def test_crea_el_mensaje_limpio(self):
        mensaje = services.crear_mensaje(DATOS, usuario_id=7, ip="10.0.0.1")
        self.assertEqual(mensaje.nombre, "Ana Quispe")
        self.assertEqual(mensaje.usuario_id, 7)
        self.assertEqual(mensaje.estado, EstadoMensaje.NUEVO)

    def test_valida_los_datos(self):
        with self.assertRaises(DatosMensajeInvalidos) as error:
            services.crear_mensaje({**DATOS, "telefono": "12345", "asunto": "otro-mas"})
        self.assertEqual(set(error.exception.campos), {"telefono", "asunto"})
        self.assertFalse(MensajeContacto.objects.exists())

    def test_sin_configuracion_de_correo_no_envia_aviso(self):
        with self.captureOnCommitCallbacks(execute=True):
            services.crear_mensaje(DATOS)
        self.assertEqual(mail.outbox, [])

    @override_settings(**CON_CORREO)
    def test_avisa_por_correo_al_confirmar(self):
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            services.crear_mensaje(DATOS)
        self.assertEqual(mail.outbox, [])

        for callback in callbacks:
            callback()

        self.assertEqual(len(mail.outbox), 1)
        correo = mail.outbox[0]
        self.assertEqual(correo.to, ["tienda@ejemplo.com"])
        self.assertEqual(correo.reply_to, ["ana@ejemplo.com"])
        self.assertIn("Sobre un pedido", correo.subject)

    @override_settings(**CON_CORREO)
    def test_si_el_correo_falla_solo_registra_el_error(self):
        with (
            mock.patch("django.core.mail.EmailMessage.send", side_effect=SMTPException),
            self.assertLogs("apps.contacto.services", level="ERROR"),
            self.captureOnCommitCallbacks(execute=True),
        ):
            mensaje = services.crear_mensaje(DATOS)
        self.assertTrue(MensajeContacto.objects.filter(pk=mensaje.pk).exists())


class CambiarEstadoTests(TestCase):
    def setUp(self):
        self.mensaje = services.crear_mensaje(DATOS)

    def test_cambia_el_estado_y_lo_registra_en_auditoria(self):
        mensaje = services.cambiar_estado(
            self.mensaje,
            EstadoMensaje.RESPONDIDO,
            usuario_id=3,
            nota=" Llamé a la clienta ",
            ip="10.0.0.9",
        )

        self.assertEqual(mensaje.estado, EstadoMensaje.RESPONDIDO)
        self.assertEqual(mensaje.atendido_por_id, 3)
        self.assertEqual(mensaje.nota_interna, "Llamé a la clienta")
        registro = RegistroAuditoria.objects.get()
        self.assertEqual(registro.accion, "cambiar_estado")
        self.assertEqual(registro.modulo, "contacto")
        self.assertEqual(registro.usuario_id, 3)
        self.assertEqual(registro.objeto_id, str(mensaje.pk))
        self.assertEqual(registro.datos_antes, {"estado": "nuevo"})
        self.assertEqual(registro.datos_despues["estado"], "respondido")
        self.assertEqual(registro.ip, "10.0.0.9")

    def test_sin_nota_conserva_la_anterior(self):
        services.cambiar_estado(self.mensaje, EstadoMensaje.EN_ATENCION, 3, nota="Revisar stock")
        mensaje = services.cambiar_estado(self.mensaje, EstadoMensaje.ARCHIVADO, 3)
        self.assertEqual(mensaje.nota_interna, "Revisar stock")
        self.assertEqual(RegistroAuditoria.objects.count(), 2)

    def test_rechaza_un_estado_desconocido(self):
        with self.assertRaises(EstadoInvalido):
            services.cambiar_estado(self.mensaje, "borrado", 3)
        self.assertFalse(RegistroAuditoria.objects.exists())


class ListarMensajesTests(TestCase):
    def setUp(self):
        self.ana = services.crear_mensaje(DATOS)
        self.luis = services.crear_mensaje(
            {**DATOS, "nombre": "Luis Mamani", "email": "luis@correo.pe", "asunto": "envios"}
        )
        services.cambiar_estado(self.luis, EstadoMensaje.ARCHIVADO, 3)

    def test_sin_filtros_devuelve_todos_del_mas_reciente(self):
        self.assertEqual(list(services.listar_mensajes()), [self.luis, self.ana])

    def test_filtra_por_estado_asunto_y_busqueda(self):
        self.assertEqual(list(services.listar_mensajes({"estado": "nuevo"})), [self.ana])
        self.assertEqual(list(services.listar_mensajes({"asunto": "envios"})), [self.luis])
        self.assertEqual(list(services.listar_mensajes({"busqueda": "CORREO.pe"})), [self.luis])
        self.assertEqual(list(services.listar_mensajes({"busqueda": "quispe"})), [self.ana])


class ConteosYAperturaTests(TestCase):
    def setUp(self):
        self.ana = services.crear_mensaje(DATOS)
        self.luis = services.crear_mensaje({**DATOS, "nombre": "Luis", "asunto": "envios"})

    def test_contar_por_estado_respeta_asunto_y_busqueda(self):
        services.cambiar_estado(self.luis, EstadoMensaje.RESPONDIDO, 3)
        self.assertEqual(
            services.contar_por_estado(),
            {"todos": 2, "nuevo": 1, "en_atencion": 0, "respondido": 1, "archivado": 0},
        )
        self.assertEqual(services.contar_por_estado({"asunto": "envios"})["todos"], 1)
        self.assertEqual(services.contar_por_estado({"busqueda": "luis"})["respondido"], 1)

    def test_contar_nuevos(self):
        self.assertEqual(services.contar_nuevos(), 2)

    def test_abrir_un_nuevo_lo_pasa_a_en_atencion(self):
        mensaje = services.abrir_mensaje(self.ana, usuario_id=5)
        self.assertEqual(mensaje.estado, EstadoMensaje.EN_ATENCION)
        self.assertEqual(mensaje.atendido_por_id, 5)
        self.assertEqual(RegistroAuditoria.objects.count(), 1)

    def test_abrir_uno_ya_atendido_no_lo_toca(self):
        services.cambiar_estado(self.ana, EstadoMensaje.ARCHIVADO, 3)
        mensaje = services.abrir_mensaje(self.ana, usuario_id=5)
        self.assertEqual(mensaje.estado, EstadoMensaje.ARCHIVADO)
        self.assertEqual(mensaje.atendido_por_id, 3)
        self.assertEqual(RegistroAuditoria.objects.count(), 1)
