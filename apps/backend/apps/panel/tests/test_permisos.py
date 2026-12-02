from django.test import TestCase

from apps.contacto import services as contacto
from apps.facturacion.tests.fabricas import crear_pedido
from apps.panel.tests.utilidades import ROLES, cliente_api, crear_cliente, crear_personal

# Qué roles pueden usar cada grupo de endpoints.
ACCESO = {
    "pedidos": {"administrador", "pedidos"},
    "inventario": {"administrador", "inventario"},
    "clientes": {"administrador"},
    "contacto": {"administrador", "pedidos"},
    "metricas": set(ROLES),
}
# Roles que solo leen un grupo: GET sí, cambios no.
SOLO_LECTURA = {"inventario": {"catalogo"}}


class PermisosDelPanelTests(TestCase):
    def setUp(self):
        self.pedido = crear_pedido(codigo="BJ-2026-0001")
        self.cliente = crear_cliente()
        mensaje = contacto.crear_mensaje(
            {"nombre": "Ana", "email": "ana@correo.pe", "asunto": "otro", "mensaje": "Hola"}
        )
        self.personal = {rol: crear_personal(rol) for rol in ROLES}
        self.rutas = {
            "pedidos": [
                ("get", "/api/panel/pedidos/"),
                ("get", "/api/panel/pedidos/BJ-2026-0001/"),
                ("post", "/api/panel/pedidos/BJ-2026-0001/estado/"),
            ],
            "inventario": [
                ("get", "/api/panel/inventario/"),
                ("get", "/api/panel/inventario/resumen/"),
                ("get", "/api/panel/inventario/movimientos/"),
                ("post", "/api/panel/inventario/entradas/"),
                ("post", "/api/panel/inventario/ajustes/"),
                ("patch", "/api/panel/inventario/1/umbral/"),
            ],
            "clientes": [
                ("get", "/api/panel/clientes/"),
                ("get", f"/api/panel/clientes/{self.cliente.pk}/"),
            ],
            "contacto": [
                ("get", "/api/panel/contacto/"),
                ("get", "/api/panel/contacto/resumen/"),
                ("get", f"/api/panel/contacto/{mensaje.pk}/"),
                ("post", f"/api/panel/contacto/{mensaje.pk}/abrir/"),
                ("post", f"/api/panel/contacto/{mensaje.pk}/estado/"),
            ],
            "metricas": [("get", "/api/panel/metricas/")],
        }

    def pedir(self, usuario, metodo, ruta):
        return getattr(cliente_api(usuario), metodo)(ruta, {}, format="json")

    def test_cada_rol_solo_entra_a_lo_suyo(self):
        for grupo, rutas in self.rutas.items():
            for rol, usuario in self.personal.items():
                for metodo, ruta in rutas:
                    with self.subTest(rol=rol, metodo=metodo, ruta=ruta):
                        respuesta = self.pedir(usuario, metodo, ruta)
                        lee = metodo == "get" and rol in SOLO_LECTURA.get(grupo, set())
                        if rol in ACCESO[grupo] or lee:
                            # Puede fallar la validación del cuerpo vacío, pero no el permiso.
                            self.assertNotIn(respuesta.status_code, (401, 403))
                        else:
                            self.assertEqual(respuesta.status_code, 403)
                            self.assertEqual(respuesta.json()["error"], "sin_permiso")

    def test_un_cliente_recibe_403_en_todo_el_panel(self):
        for rutas in self.rutas.values():
            for metodo, ruta in rutas:
                with self.subTest(metodo=metodo, ruta=ruta):
                    respuesta = self.pedir(self.cliente, metodo, ruta)
                    self.assertEqual(respuesta.status_code, 403)
                    self.assertEqual(respuesta.json()["error"], "sin_permiso")

    def test_sin_sesion_recibe_401(self):
        for rutas in self.rutas.values():
            for metodo, ruta in rutas:
                with self.subTest(metodo=metodo, ruta=ruta):
                    self.assertEqual(self.pedir(None, metodo, ruta).status_code, 401)
