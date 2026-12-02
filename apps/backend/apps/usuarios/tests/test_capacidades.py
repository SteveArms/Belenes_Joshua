from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from rest_framework.response import Response
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from apps.usuarios import roles, services
from apps.usuarios.permisos import TieneCapacidad

Usuario = get_user_model()
YO = "/api/usuarios/yo/"
TODAS = [
    "catalogo.ver",
    "catalogo.gestionar",
    "inventario.ver",
    "inventario.gestionar",
    "pedidos.gestionar",
    "clientes.ver",
    "contacto.gestionar",
]


def crear_personal(email, rol):
    usuario = Usuario.objects.create_user(email=email, password="Clave-segura-1")
    services.asignar_rol(email, rol)
    usuario.refresh_from_db()
    return usuario


class VistaDePedidos(APIView):
    permission_classes = (TieneCapacidad("pedidos.gestionar"),)

    def get(self, request):
        return Response({"ok": True})


class CapacidadesPorRolTests(TestCase):
    def test_capacidades_de_cada_rol(self):
        esperadas = {
            "administrador": (["administrador"], TODAS),
            "catalogo": (["catalogo"], ["catalogo.ver", "catalogo.gestionar", "inventario.ver"]),
            "inventario": (
                ["inventario"],
                ["catalogo.ver", "inventario.ver", "inventario.gestionar"],
            ),
            "pedidos": (["pedidos"], ["pedidos.gestionar", "contacto.gestionar"]),
        }
        for rol, (roles_esperados, capacidades) in esperadas.items():
            with self.subTest(rol=rol):
                acceso = services.obtener_acceso(crear_personal(f"{rol}@ejemplo.com", rol))
                self.assertTrue(acceso.es_personal)
                self.assertEqual(list(acceso.roles), roles_esperados)
                self.assertEqual(list(acceso.capacidades), capacidades)

    def test_varios_grupos_suman_capacidades(self):
        usuario = crear_personal("doble@ejemplo.com", "catalogo")
        usuario.groups.add(Group.objects.get(name=roles.ENCARGADO_PEDIDOS))
        acceso = services.obtener_acceso(usuario)
        self.assertEqual(list(acceso.roles), ["catalogo", "pedidos"])
        self.assertEqual(
            list(acceso.capacidades),
            [
                "catalogo.ver",
                "catalogo.gestionar",
                "inventario.ver",
                "pedidos.gestionar",
                "contacto.gestionar",
            ],
        )

    def test_cliente_normal_no_tiene_capacidades(self):
        cliente = Usuario.objects.create_user(email="cliente@ejemplo.com", password="x")
        self.assertEqual(services.obtener_acceso(cliente), services.SIN_ACCESO)

    def test_staff_sin_grupo_de_la_tienda_no_es_personal(self):
        usuario = Usuario.objects.create_user(
            email="staff@ejemplo.com", password="x", is_staff=True
        )
        usuario.groups.add(Group.objects.create(name="Otro grupo"))
        self.assertEqual(services.obtener_acceso(usuario), services.SIN_ACCESO)

    def test_grupo_sin_staff_no_es_personal(self):
        usuario = crear_personal("exstaff@ejemplo.com", "administrador")
        usuario.is_staff = False
        usuario.save()
        self.assertEqual(services.obtener_acceso(usuario), services.SIN_ACCESO)

    def test_capacidad_inexistente_falla_al_declararla(self):
        with self.assertRaises(ValueError):
            TieneCapacidad("pedidos.borrar_todo")


class YoTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_cliente_recibe_acceso_vacio(self):
        cliente = Usuario.objects.create_user(email="cliente@ejemplo.com", password="x")
        self.client.force_authenticate(cliente)
        cuerpo = self.client.get(YO).json()
        self.assertEqual(cuerpo["email"], "cliente@ejemplo.com")
        self.assertIs(cuerpo["es_personal"], False)
        self.assertEqual(cuerpo["roles"], [])
        self.assertEqual(cuerpo["capacidades"], [])

    def test_personal_recibe_roles_y_capacidades(self):
        self.client.force_authenticate(crear_personal("pedidos@ejemplo.com", "pedidos"))
        cuerpo = self.client.get(YO).json()
        self.assertIs(cuerpo["es_personal"], True)
        self.assertEqual(cuerpo["roles"], ["pedidos"])
        self.assertEqual(cuerpo["capacidades"], ["pedidos.gestionar", "contacto.gestionar"])


class TieneCapacidadTests(TestCase):
    def pedir(self, usuario=None):
        request = APIRequestFactory().get("/prueba/")
        if usuario is not None:
            force_authenticate(request, user=usuario)
        respuesta = VistaDePedidos.as_view()(request)
        respuesta.render()
        return respuesta

    def test_con_la_capacidad_pasa(self):
        self.assertEqual(self.pedir(crear_personal("p@ejemplo.com", "pedidos")).status_code, 200)

    def test_administrador_pasa(self):
        admin = crear_personal("a@ejemplo.com", "administrador")
        self.assertEqual(self.pedir(admin).status_code, 200)

    def test_personal_sin_la_capacidad_recibe_403(self):
        respuesta = self.pedir(crear_personal("c@ejemplo.com", "catalogo"))
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.data["error"], "sin_permiso")
        self.assertTrue(respuesta.data["detalle"])

    def test_cliente_recibe_403(self):
        cliente = Usuario.objects.create_user(email="cliente@ejemplo.com", password="x")
        respuesta = self.pedir(cliente)
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.data["error"], "sin_permiso")

    def test_sin_sesion_recibe_401(self):
        respuesta = self.pedir()
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(respuesta.data["error"], "no_autenticado")


class LoginDevuelveAccesoTests(TestCase):
    def test_login_incluye_capacidades_del_personal(self):
        crear_personal("pedidos@ejemplo.com", "pedidos")
        cuerpo = (
            APIClient()
            .post(
                "/api/usuarios/login/",
                {"email": "pedidos@ejemplo.com", "password": "Clave-segura-1"},
                format="json",
            )
            .json()
        )
        self.assertIs(cuerpo["es_personal"], True)
        self.assertEqual(cuerpo["capacidades"], ["pedidos.gestionar", "contacto.gestionar"])

    def test_registro_de_un_cliente_sin_acceso(self):
        cuerpo = (
            APIClient()
            .post(
                "/api/usuarios/registro/",
                {
                    "email": "nuevo@ejemplo.com",
                    "password": "Clave-segura-1",
                    "first_name": "Ana",
                    "last_name": "Pérez",
                },
                format="json",
            )
            .json()
        )
        self.assertIs(cuerpo["es_personal"], False)
        self.assertEqual((cuerpo["roles"], cuerpo["capacidades"]), ([], []))
