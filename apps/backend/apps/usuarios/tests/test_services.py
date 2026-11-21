from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.usuarios.exceptions import DireccionNoEncontrada
from apps.usuarios.services import marcar_direccion_principal, obtener_emails_por_ids
from apps.usuarios.tests.test_models import crear_direccion

Usuario = get_user_model()


class MarcarDireccionPrincipalTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="ana@ejemplo.com", password="clave-segura-1"
        )

    def test_marca_la_primera_principal(self):
        direccion = crear_direccion(self.usuario)
        marcar_direccion_principal(self.usuario.pk, direccion.pk)
        direccion.refresh_from_db()
        self.assertTrue(direccion.es_principal)

    def test_cambia_la_principal_y_desmarca_la_anterior(self):
        anterior = crear_direccion(self.usuario, es_principal=True)
        nueva = crear_direccion(self.usuario)

        marcar_direccion_principal(self.usuario.pk, nueva.pk)

        anterior.refresh_from_db()
        nueva.refresh_from_db()
        self.assertFalse(anterior.es_principal)
        self.assertTrue(nueva.es_principal)
        self.assertEqual(self.usuario.direcciones.filter(es_principal=True).count(), 1)

    def test_si_ya_es_principal_no_cambia_nada(self):
        direccion = crear_direccion(self.usuario, es_principal=True)
        marcar_direccion_principal(self.usuario.pk, direccion.pk)
        direccion.refresh_from_db()
        self.assertTrue(direccion.es_principal)

    def test_no_afecta_direcciones_de_otro_usuario(self):
        otro = Usuario.objects.create_user(email="luis@ejemplo.com", password="clave-segura-1")
        de_otro = crear_direccion(otro, es_principal=True)
        propia = crear_direccion(self.usuario)

        marcar_direccion_principal(self.usuario.pk, propia.pk)

        de_otro.refresh_from_db()
        self.assertTrue(de_otro.es_principal)

    def test_rechaza_direccion_de_otro_usuario(self):
        otro = Usuario.objects.create_user(email="luis@ejemplo.com", password="clave-segura-1")
        de_otro = crear_direccion(otro)
        with self.assertRaises(DireccionNoEncontrada):
            marcar_direccion_principal(self.usuario.pk, de_otro.pk)
        de_otro.refresh_from_db()
        self.assertFalse(de_otro.es_principal)


class ObtenerEmailsPorIdsTests(TestCase):
    def test_devuelve_los_emails_de_los_ids_existentes(self):
        ana = Usuario.objects.create_user(email="ana@ejemplo.com", password="clave-segura-1")
        luis = Usuario.objects.create_user(email="luis@ejemplo.com", password="clave-segura-1")

        with self.assertNumQueries(1):
            emails = obtener_emails_por_ids(iter([ana.pk, luis.pk, 999]))

        self.assertEqual(emails, {ana.pk: "ana@ejemplo.com", luis.pk: "luis@ejemplo.com"})

    def test_sin_ids_devuelve_un_diccionario_vacio(self):
        self.assertEqual(obtener_emails_por_ids([]), {})


class EnlaceWhatsappTests(TestCase):
    def test_formatos_de_celular(self):
        from apps.usuarios.services import enlace_whatsapp

        for telefono in ("987654321", "+51 987 654 321", "51-987-654-321"):
            with self.subTest(telefono=telefono):
                self.assertEqual(enlace_whatsapp(telefono), "https://wa.me/51987654321")
        for telefono in ("", "123", "014445566"):
            with self.subTest(telefono=telefono):
                self.assertIsNone(enlace_whatsapp(telefono))
