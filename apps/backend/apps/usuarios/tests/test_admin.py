from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.usuarios.models import Direccion
from apps.usuarios.tests.test_models import crear_direccion

Usuario = get_user_model()


class AdminUsuariosTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_superuser(email="admin@ejemplo.com", password="clave-segura-1")
        self.client.force_login(self.admin)

    def test_paginas_del_admin_cargan(self):
        crear_direccion(self.admin)
        rutas = [
            "/admin/usuarios/usuario/",
            "/admin/usuarios/usuario/add/",
            f"/admin/usuarios/usuario/{self.admin.pk}/change/",
            "/admin/usuarios/direccion/",
            "/admin/usuarios/direccion/add/",
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 200)

    def test_crear_usuario_desde_el_admin(self):
        respuesta = self.client.post(
            "/admin/usuarios/usuario/add/",
            {
                "email": "Nuevo@Ejemplo.com",
                "password1": "Navidad-2026!",
                "password2": "Navidad-2026!",
                # Formulario de gestión del inline de direcciones (vacío).
                "direcciones-TOTAL_FORMS": "0",
                "direcciones-INITIAL_FORMS": "0",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(Usuario.objects.filter(email="nuevo@ejemplo.com").exists())

    def test_admin_rechaza_segunda_direccion_principal_sin_error_500(self):
        crear_direccion(self.admin, es_principal=True)
        respuesta = self.client.post(
            "/admin/usuarios/direccion/add/",
            {
                "usuario": self.admin.pk,
                "nombre_destinatario": "Ana",
                "direccion": "Jr. Luna 45",
                "ciudad": "Cusco",
                "departamento": "Cusco",
                "telefono": "999111222",
                "es_principal": "on",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "ya tiene una dirección principal")
        self.assertEqual(Direccion.objects.filter(es_principal=True).count(), 1)
