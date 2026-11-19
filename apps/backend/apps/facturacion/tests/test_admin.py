from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.facturacion.models import EstadoPedido, Pedido
from apps.facturacion.tests.fabricas import DIRECCION, crear_carrito_con
from apps.facturacion.tests.test_crear_pedido import ENVIO, BasePedidoTests
from apps.usuarios import roles

Usuario = get_user_model()
CLAVE = "clave-segura"


def crear_staff(email, rol=None, superusuario=False):
    if superusuario:
        return Usuario.objects.create_superuser(email=email, password=CLAVE)
    usuario = Usuario.objects.create_user(email=email, password=CLAVE, is_staff=True)
    if rol:
        usuario.groups.add(Group.objects.get(name=rol))
    return usuario


def url_estado(pedido, estado):
    return reverse("admin:facturacion_pedido_estado", args=[pedido.pk, estado])


class ConfiguracionTiendaAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_staff("admin@belenes.pe", superusuario=True))

    def test_el_listado_lleva_al_unico_registro(self):
        respuesta = self.client.get(reverse("admin:facturacion_configuraciontienda_changelist"))
        self.assertRedirects(
            respuesta, reverse("admin:facturacion_configuraciontienda_change", args=[1])
        )

    def test_no_se_puede_agregar_otra(self):
        respuesta = self.client.get(reverse("admin:facturacion_configuraciontienda_add"))
        self.assertEqual(respuesta.status_code, 403)


class PedidoAdminTests(BasePedidoTests):
    def setUp(self):
        super().setUp()
        self.pedido = self.crear()
        self.encargado = crear_staff("pedidos@belenes.pe", roles.ENCARGADO_PEDIDOS)
        self.client.force_login(self.encargado)
        self.detalle = reverse("admin:facturacion_pedido_change", args=[self.pedido.pk])

    def test_listado_con_estado_y_busqueda(self):
        listado = reverse("admin:facturacion_pedido_changelist")
        respuesta = self.client.get(listado)
        self.assertContains(respuesta, self.pedido.codigo)
        self.assertContains(respuesta, "S/ 84.80")
        self.assertContains(respuesta, "Pendiente")

        for termino in (self.pedido.codigo, "Quispe", "987654321"):
            with self.subTest(termino=termino):
                self.assertContains(self.client.get(listado, {"q": termino}), self.pedido.codigo)
        self.assertNotContains(self.client.get(listado, {"q": "Pérez"}), self.pedido.codigo)
        self.assertContains(
            self.client.get(listado, {"estado__exact": "pendiente"}), self.pedido.codigo
        )

    def test_detalle_con_lineas_historial_whatsapp_y_acciones(self):
        respuesta = self.client.get(self.detalle)
        self.assertContains(respuesta, "Esfera roja")
        self.assertContains(respuesta, "Nro 1")
        self.assertContains(respuesta, "Historial de estados")
        self.assertContains(respuesta, 'href="https://wa.me/51987654321"')
        self.assertContains(respuesta, "Abrir chat de WhatsApp con Ana Quispe")
        self.assertContains(respuesta, url_estado(self.pedido, EstadoPedido.CONFIRMADO))
        self.assertContains(respuesta, "Cancelar pedido")
        self.assertNotContains(respuesta, url_estado(self.pedido, EstadoPedido.PAGADO))
        self.assertNotContains(respuesta, 'name="_save"')

    def test_los_datos_no_se_pueden_editar_ni_borrar(self):
        respuesta = self.client.post(self.detalle, {"estado": "entregado", "total": "1.00"})
        self.assertEqual(respuesta.status_code, 403)
        borrar = reverse("admin:facturacion_pedido_delete", args=[self.pedido.pk])
        self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 403)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, EstadoPedido.PENDIENTE)

    def test_cambiar_estado_pasa_por_el_servicio(self):
        url = url_estado(self.pedido, EstadoPedido.CONFIRMADO)
        self.assertContains(self.client.get(url), "Confirmar pedido")

        respuesta = self.client.post(url, {"comentario": "Pago coordinado"})

        self.assertRedirects(respuesta, self.detalle)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, EstadoPedido.CONFIRMADO)
        cambio = self.pedido.historial.last()
        self.assertEqual(
            (cambio.estado_nuevo, cambio.usuario_id, cambio.comentario),
            (EstadoPedido.CONFIRMADO, self.encargado.pk, "Pago coordinado"),
        )
        self.assertEqual(self.vendibles(), (3, 1))

    def test_cancelar_un_confirmado_pide_el_motivo(self):
        self.client.post(url_estado(self.pedido, EstadoPedido.CONFIRMADO))
        url = url_estado(self.pedido, EstadoPedido.CANCELADO)

        respuesta = self.client.post(url, {"comentario": ""})
        self.assertContains(respuesta, "Escribe el motivo de la cancelación.")
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, EstadoPedido.CONFIRMADO)

        self.client.post(url, {"comentario": "El cliente desistió"})
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, EstadoPedido.CANCELADO)
        self.assertEqual(self.pedido.motivo_cancelacion, "El cliente desistió")
        self.assertEqual(self.vendibles(), (5, 2))

    def test_transicion_que_no_corresponde(self):
        respuesta = self.client.post(url_estado(self.pedido, EstadoPedido.ENTREGADO))
        self.assertRedirects(respuesta, self.detalle)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, EstadoPedido.PENDIENTE)

    def test_envio_ofrece_marcar_como_enviado(self):
        pedido = self.crear(
            ENVIO, carrito_=crear_carrito_con((self.esfera, 1)), usuario_id=None, **DIRECCION
        )
        for estado in (EstadoPedido.CONFIRMADO, EstadoPedido.PAGADO):
            self.client.post(url_estado(pedido, estado))
        respuesta = self.client.get(reverse("admin:facturacion_pedido_change", args=[pedido.pk]))
        self.assertContains(respuesta, "Marcar como enviado")
        self.assertNotContains(respuesta, "Marcar como listo para recojo")
        self.assertContains(respuesta, "Miraflores")

    def test_sin_permiso_de_cambio_no_puede_cambiar_el_estado(self):
        solo_lectura = crear_staff("lectura@belenes.pe")
        solo_lectura.user_permissions.add(
            *Group.objects.get(name=roles.ENCARGADO_PEDIDOS).permissions.exclude(
                codename="change_pedido"
            )
        )
        self.client.force_login(solo_lectura)
        self.assertEqual(self.client.get(self.detalle).status_code, 200)
        self.assertNotContains(self.client.get(self.detalle), "Confirmar pedido")
        respuesta = self.client.post(url_estado(self.pedido, EstadoPedido.CONFIRMADO))
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(Pedido.objects.get().estado, EstadoPedido.PENDIENTE)

    def test_otros_roles_no_ven_pedidos(self):
        self.client.force_login(crear_staff("stock@belenes.pe", roles.ENCARGADO_INVENTARIO))
        self.assertEqual(self.client.get(self.detalle).status_code, 403)
