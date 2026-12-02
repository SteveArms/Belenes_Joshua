from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.auditoria.models import RegistroAuditoria
from apps.contacto import services
from apps.contacto.models import EstadoMensaje
from apps.usuarios import roles

Usuario = get_user_model()

LISTADO = reverse("admin:contacto_mensajecontacto_changelist")
DATOS = {
    "nombre": "Ana Quispe",
    "email": "ana@ejemplo.com",
    "asunto": "envios",
    "mensaje": "¿Hacen envíos a Cusco?",
}


def personal(rol):
    usuario = Usuario.objects.create_user(
        email=f"{rol.split()[-1].lower()}@belenes.pe", password="x", is_staff=True
    )
    usuario.groups.add(Group.objects.get(name=rol))
    return usuario


class MensajeContactoAdminTests(TestCase):
    def setUp(self):
        self.mensaje = services.crear_mensaje(DATOS)
        self.encargado = personal(roles.ENCARGADO_PEDIDOS)
        self.client.force_login(self.encargado)

    def test_listado_con_filtros_y_busqueda(self):
        self.assertContains(self.client.get(LISTADO), "Ana Quispe")
        self.assertContains(self.client.get(LISTADO, {"estado__exact": "nuevo"}), "Ana Quispe")
        self.assertNotContains(
            self.client.get(LISTADO, {"asunto__exact": "pedido"}), "ana@ejemplo.com"
        )
        self.assertContains(self.client.get(LISTADO, {"q": "ana@ejemplo"}), "Ana Quispe")

    def test_cambiar_el_estado_pasa_por_el_servicio(self):
        url = reverse("admin:contacto_mensajecontacto_change", args=[self.mensaje.pk])
        respuesta = self.client.post(
            url, {"estado": "respondido", "nota_interna": "Respondido por correo"}
        )

        self.assertEqual(respuesta.status_code, 302)
        self.mensaje.refresh_from_db()
        self.assertEqual(self.mensaje.estado, EstadoMensaje.RESPONDIDO)
        self.assertEqual(self.mensaje.atendido_por_id, self.encargado.pk)
        self.assertEqual(
            RegistroAuditoria.objects.get(modulo="contacto").usuario_id, self.encargado.pk
        )

    def test_no_se_pueden_crear_desde_el_admin(self):
        self.assertEqual(
            self.client.get(reverse("admin:contacto_mensajecontacto_add")).status_code, 403
        )

    def test_otros_roles_no_ven_los_mensajes(self):
        self.client.force_login(personal(roles.ENCARGADO_CATALOGO))
        self.assertEqual(self.client.get(LISTADO).status_code, 403)
