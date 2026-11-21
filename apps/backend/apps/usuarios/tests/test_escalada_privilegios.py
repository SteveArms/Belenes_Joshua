from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.usuarios import roles

Usuario = get_user_model()
CLAVE = "Clave-segura-1"
CAMPOS_PROHIBIDOS = {
    "is_staff": True,
    "is_superuser": True,
    "groups": [1, 2, 3, 4],
    "roles": ["administrador"],
    "capacidades": ["clientes.ver"],
    "es_personal": True,
    "user_permissions": [1],
}


class EscaladaDePrivilegiosTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.ids_grupos = list(
            Group.objects.filter(name__in=roles.PERMISOS).values_list("pk", flat=True)
        )

    def assertSinPrivilegios(self, usuario):
        usuario.refresh_from_db()
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)
        self.assertFalse(usuario.groups.exists())
        self.assertFalse(usuario.user_permissions.exists())
        cuerpo = self.client.get("/api/usuarios/yo/").json()
        self.assertIs(cuerpo["es_personal"], False)
        self.assertEqual(cuerpo["capacidades"], [])

    def test_registro_ignora_campos_de_rol(self):
        datos = {
            "email": "nuevo@ejemplo.com",
            "password": CLAVE,
            "first_name": "Ana",
            "last_name": "Pérez",
            **CAMPOS_PROHIBIDOS,
            "groups": self.ids_grupos,
        }
        respuesta = self.client.post("/api/usuarios/registro/", datos, format="json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertSinPrivilegios(Usuario.objects.get(email="nuevo@ejemplo.com"))

    def test_perfil_ignora_campos_de_rol(self):
        usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)
        self.client.force_authenticate(usuario)
        datos = {"first_name": "Ana", **CAMPOS_PROHIBIDOS, "groups": self.ids_grupos}
        for metodo in (self.client.patch, self.client.put):
            with self.subTest(metodo=metodo.__name__):
                metodo("/api/usuarios/perfil/", datos, format="json")
                self.assertSinPrivilegios(usuario)

    def test_perfil_no_quita_el_rol_al_personal(self):
        usuario = Usuario.objects.create_user(email="staff@ejemplo.com", password=CLAVE)
        usuario.is_staff = True
        usuario.save()
        usuario.groups.add(Group.objects.get(name=roles.ENCARGADO_PEDIDOS))
        self.client.force_authenticate(usuario)
        datos = {"is_staff": False, "groups": [], "roles": []}
        self.client.patch("/api/usuarios/perfil/", datos, format="json")
        usuario.refresh_from_db()
        self.assertTrue(usuario.is_staff)
        self.assertEqual(
            list(usuario.groups.values_list("name", flat=True)), [roles.ENCARGADO_PEDIDOS]
        )
