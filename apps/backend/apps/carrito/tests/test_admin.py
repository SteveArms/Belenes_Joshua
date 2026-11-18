from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.carrito.models import EstadoCarrito
from apps.carrito.tests.fabricas import crear_carrito, crear_item
from apps.catalogo.tests.fabricas import crear_producto
from apps.usuarios import roles

LISTADO = "/admin/carrito/carrito/"
Usuario = get_user_model()


class AdminCarritoTests(TestCase):
    def setUp(self):
        admin = Usuario.objects.create_superuser(email="admin@ejemplo.com", password="clave-1")
        self.client.force_login(admin)
        self.ana = Usuario.objects.create_user(email="ana@ejemplo.com", password="clave-1")
        casa = crear_producto(
            nombre="Casa colonial", variantes=[{"nombre": "Nro 0"}, {"nombre": "Nro 1"}]
        )
        self.nro_0, self.nro_1 = casa.variantes.order_by("orden")
        self.de_ana = crear_carrito(usuario_id=self.ana.pk)
        crear_item(self.de_ana, self.nro_0.pk, cantidad=2)
        crear_item(self.de_ana, self.nro_1.pk, cantidad=3)
        self.de_invitado = crear_carrito(estado=EstadoCarrito.ABANDONADO)
        self.huerfano = crear_carrito(usuario_id=999_999)

    def filas(self, query=""):
        respuesta = self.client.get(f"{LISTADO}?{query}")
        self.assertEqual(respuesta.status_code, 200)
        return {carrito.pk for carrito in respuesta.context["cl"].result_list}

    def test_listado_con_dueno_items_y_unidades(self):
        with self.assertNumQueries(8):
            respuesta = self.client.get(LISTADO)

        self.assertContains(respuesta, "ana@ejemplo.com")
        self.assertContains(respuesta, "Invitado")
        self.assertContains(respuesta, "Usuario 999999 no encontrado")
        self.assertContains(respuesta, '<td class="field-cantidad_items">2</td>', html=True)
        self.assertContains(respuesta, '<td class="field-unidades">5</td>', html=True)

    def test_filtros_por_estado_y_tipo(self):
        self.assertEqual(self.filas("estado=abandonado"), {self.de_invitado.pk})
        self.assertEqual(self.filas("tipo=invitado"), {self.de_invitado.pk})
        self.assertEqual(self.filas("tipo=usuario"), {self.de_ana.pk, self.huerfano.pk})

    def test_detalle_con_items_del_catalogo(self):
        crear_item(self.de_ana, 888_888)

        respuesta = self.client.get(f"{LISTADO}{self.de_ana.pk}/change/")

        for texto in ("ana@ejemplo.com", "Casa colonial", "Nro 1", self.nro_1.sku):
            self.assertContains(respuesta, texto)
        self.assertContains(respuesta, "Variante 888888 no encontrada")
        self.assertNotContains(respuesta, 'name="_save"')

    def test_es_solo_de_consulta(self):
        self.assertEqual(self.client.get(f"{LISTADO}add/").status_code, 403)
        respuesta = self.client.post(f"{LISTADO}{self.de_ana.pk}/delete/", {"post": "yes"})
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(self.de_ana.__class__.objects.filter(pk=self.de_ana.pk).exists())

    def test_el_rol_administrador_puede_consultarlos(self):
        staff = Usuario.objects.create_user(email="rol@ejemplo.com", password="clave-1")
        roles_grupo = staff.groups.model.objects.get(name=roles.ADMINISTRADOR)
        staff.is_staff = True
        staff.save()
        staff.groups.add(roles_grupo)
        self.client.force_login(staff)

        self.assertEqual(self.client.get(LISTADO).status_code, 200)
        self.assertEqual(self.client.get(f"{LISTADO}{self.de_ana.pk}/change/").status_code, 200)
