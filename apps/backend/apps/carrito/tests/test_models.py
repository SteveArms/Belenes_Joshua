import uuid

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.carrito.models import Carrito, EstadoCarrito
from apps.carrito.tests.fabricas import crear_carrito, crear_item


class CarritoTests(TestCase):
    def assertRechaza(self, **campos):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Carrito.objects.create(**campos)

    def test_de_usuario_o_de_invitado(self):
        self.assertFalse(crear_carrito(usuario_id=7).es_de_invitado)
        self.assertTrue(crear_carrito().es_de_invitado)
        self.assertEqual(crear_carrito().estado, EstadoCarrito.ACTIVO)

    def test_sin_dueno_o_con_ambos_se_rechaza(self):
        self.assertRechaza()
        self.assertRechaza(usuario_id=7, token_invitado=uuid.uuid4())

    def test_la_validacion_del_modelo_explica_el_error(self):
        with self.assertRaisesMessage(ValidationError, "a un usuario o a un invitado"):
            Carrito().full_clean()

    def test_un_solo_carrito_activo_por_usuario(self):
        crear_carrito(usuario_id=7)
        self.assertRechaza(usuario_id=7)

    def test_varios_carritos_cerrados_por_usuario(self):
        crear_carrito(usuario_id=7, estado=EstadoCarrito.CONVERTIDO)
        crear_carrito(usuario_id=7, estado=EstadoCarrito.ABANDONADO)
        crear_carrito(usuario_id=7)
        self.assertEqual(Carrito.objects.filter(usuario_id=7).count(), 3)

    def test_token_de_invitado_unico(self):
        token = uuid.uuid4()
        crear_carrito(token_invitado=token)
        self.assertRechaza(token_invitado=token)


class ItemCarritoTests(TestCase):
    def setUp(self):
        self.carrito = crear_carrito(usuario_id=7)

    def test_una_variante_una_sola_vez_por_carrito(self):
        crear_item(self.carrito, variante_id=1)
        crear_item(crear_carrito(), variante_id=1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_item(self.carrito, variante_id=1)

    def test_cantidad_entre_1_y_10(self):
        crear_item(self.carrito, variante_id=1, cantidad=1)
        crear_item(self.carrito, variante_id=2, cantidad=10)
        for cantidad in (0, 11):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    crear_item(self.carrito, variante_id=3, cantidad=cantidad)

    def test_borrar_el_carrito_borra_sus_items(self):
        crear_item(self.carrito, variante_id=1)
        self.carrito.delete()
        self.assertFalse(self.carrito.items.model.objects.exists())
