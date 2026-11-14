from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.usuarios.models import Direccion

Usuario = get_user_model()


def crear_direccion(usuario, **campos):
    datos = {
        "nombre_destinatario": "Ana Pérez",
        "direccion": "Av. Siempre Viva 123",
        "ciudad": "Lima",
        "departamento": "Lima",
        "telefono": "999888777",
    }
    datos.update(campos)
    return Direccion.objects.create(usuario=usuario, **datos)


class UsuarioManagerTests(TestCase):
    def test_auth_user_model_es_usuario(self):
        self.assertEqual(Usuario._meta.label, "usuarios.Usuario")

    def test_create_user_con_email(self):
        usuario = Usuario.objects.create_user(email="Ana@Ejemplo.COM", password="clave-segura-1")
        self.assertEqual(usuario.email, "ana@ejemplo.com")
        self.assertTrue(usuario.check_password("clave-segura-1"))
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)
        self.assertIsNotNone(usuario.fecha_creacion)
        self.assertEqual(usuario.telefono, "")

    def test_usuario_no_tiene_username(self):
        self.assertNotIn("username", [f.name for f in Usuario._meta.get_fields()])
        self.assertEqual(Usuario.USERNAME_FIELD, "email")

    def test_create_user_sin_email_falla(self):
        with self.assertRaises(ValueError):
            Usuario.objects.create_user(email="", password="clave-segura-1")

    def test_create_superuser(self):
        admin = Usuario.objects.create_superuser(
            email="admin@ejemplo.com", password="clave-segura-1"
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_create_superuser_rechaza_is_staff_false(self):
        with self.assertRaises(ValueError):
            Usuario.objects.create_superuser(
                email="admin@ejemplo.com", password="clave-segura-1", is_staff=False
            )

    def test_email_unico_sin_importar_mayusculas(self):
        Usuario.objects.create_user(email="ana@ejemplo.com", password="clave-segura-1")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Usuario.objects.create(email="ANA@ejemplo.com")

    def test_full_clean_detecta_email_duplicado(self):
        Usuario.objects.create_user(email="ana@ejemplo.com", password="clave-segura-1")
        with self.assertRaises(ValidationError):
            Usuario(email="ana@ejemplo.com", password="x").full_clean()

    def test_login_con_email_sin_importar_mayusculas(self):
        Usuario.objects.create_user(email="ana@ejemplo.com", password="clave-segura-1")
        usuario = authenticate(username="ANA@Ejemplo.com", password="clave-segura-1")
        self.assertIsNotNone(usuario)


class DireccionTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="ana@ejemplo.com", password="clave-segura-1"
        )

    def test_crear_direccion(self):
        direccion = crear_direccion(self.usuario)
        self.assertFalse(direccion.es_principal)
        self.assertEqual(direccion.referencia, "")
        self.assertEqual(list(self.usuario.direcciones.all()), [direccion])

    def test_solo_una_direccion_principal_por_usuario(self):
        crear_direccion(self.usuario, es_principal=True)
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_direccion(self.usuario, es_principal=True)

    def test_varias_direcciones_no_principales(self):
        crear_direccion(self.usuario)
        crear_direccion(self.usuario)
        self.assertEqual(self.usuario.direcciones.count(), 2)

    def test_otro_usuario_puede_tener_su_propia_principal(self):
        otro = Usuario.objects.create_user(email="luis@ejemplo.com", password="clave-segura-1")
        crear_direccion(self.usuario, es_principal=True)
        crear_direccion(otro, es_principal=True)
        self.assertEqual(Direccion.objects.filter(es_principal=True).count(), 2)

    def test_full_clean_detecta_segunda_principal(self):
        crear_direccion(self.usuario, es_principal=True)
        nueva = Direccion(
            usuario=self.usuario,
            nombre_destinatario="Ana",
            direccion="Jr. Luna 45",
            ciudad="Cusco",
            departamento="Cusco",
            telefono="999111222",
            es_principal=True,
        )
        with self.assertRaises(ValidationError):
            nueva.full_clean()
