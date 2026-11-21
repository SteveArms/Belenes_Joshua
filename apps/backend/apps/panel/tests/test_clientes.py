from django.test import TestCase

from apps.facturacion.models import EstadoPedido
from apps.facturacion.tests.fabricas import crear_pedido
from apps.panel.tests.utilidades import cliente_api, crear_cliente, crear_personal
from apps.usuarios import services as usuarios

CLIENTES = "/api/panel/clientes/"


class _BaseClientesDelPanelTests(TestCase):
    def setUp(self):
        self.ana = crear_cliente(
            "ana@correo.pe", first_name="Ana", last_name="Quispe", telefono="987654321"
        )
        self.luis = crear_cliente("luis@correo.pe", first_name="Luis", last_name="Rojas")
        crear_cliente("sin.nombre@correo.pe")
        self.admin = crear_personal("administrador")
        self.api = cliente_api(self.admin)


class ClientesDelPanelTests(_BaseClientesDelPanelTests):
    def test_listado_sin_personal(self):
        cuerpo = self.api.get(CLIENTES).json()
        emails = {c["email"] for c in cuerpo["results"]}
        self.assertEqual(emails, {"ana@correo.pe", "luis@correo.pe", "sin.nombre@correo.pe"})
        self.assertNotIn(self.admin.email, emails)

    def test_nombre_e_iniciales(self):
        filas = {c["email"]: c for c in self.api.get(CLIENTES).json()["results"]}
        self.assertEqual(filas["ana@correo.pe"]["nombre"], "Ana Quispe")
        self.assertEqual(filas["ana@correo.pe"]["iniciales"], "AQ")
        self.assertEqual(filas["ana@correo.pe"]["telefono"], "987654321")
        self.assertEqual(filas["sin.nombre@correo.pe"]["iniciales"], "S")

    def test_busqueda(self):
        for texto in ("quispe", "ana q", "98765", "ana@correo"):
            with self.subTest(texto=texto):
                cuerpo = self.api.get(CLIENTES, {"q": texto}).json()
                self.assertEqual([c["email"] for c in cuerpo["results"]], ["ana@correo.pe"])

    def test_detalle_con_compras(self):
        usuarios.crear_direccion(
            self.ana.pk,
            {
                "nombre_destinatario": "Ana Quispe",
                "direccion": "Av. Arequipa 100",
                "ciudad": "Lima",
                "departamento": "Lima",
                "es_principal": True,
            },
        )
        for codigo, estado, total in (
            ("BJ-2026-0001", EstadoPedido.PAGADO, "50.00"),
            ("BJ-2026-0002", EstadoPedido.ENTREGADO, "30.00"),
            ("BJ-2026-0003", EstadoPedido.ENVIADO, "20.00"),
            ("BJ-2026-0004", EstadoPedido.PENDIENTE, "99.00"),
            ("BJ-2026-0005", EstadoPedido.CANCELADO, "99.00"),
        ):
            crear_pedido(
                codigo=codigo, estado=estado, subtotal=total, total=total, usuario_id=self.ana.pk
            )
        crear_pedido(codigo="BJ-2026-0006", estado=EstadoPedido.PAGADO, usuario_id=self.luis.pk)

        cuerpo = self.api.get(f"{CLIENTES}{self.ana.pk}/").json()
        self.assertEqual(cuerpo["email"], "ana@correo.pe")
        self.assertEqual(cuerpo["direccion_principal"]["direccion"], "Av. Arequipa 100")
        self.assertIn("fecha_registro", cuerpo)
        self.assertEqual(cuerpo["total_gastado"], "100.00")
        self.assertEqual(cuerpo["cantidad_pedidos"], 5)
        self.assertEqual(
            {p["codigo"]: p["estado"] for p in cuerpo["pedidos"]}["BJ-2026-0005"], "cancelado"
        )

    def test_cliente_sin_pedidos_ni_direccion(self):
        cuerpo = self.api.get(f"{CLIENTES}{self.luis.pk}/").json()
        self.assertIsNone(cuerpo["direccion_principal"])
        self.assertEqual((cuerpo["total_gastado"], cuerpo["cantidad_pedidos"]), ("0.00", 0))

    def test_el_personal_no_es_un_cliente(self):
        self.assertEqual(self.api.get(f"{CLIENTES}{self.admin.pk}/").status_code, 404)

    def test_solo_lectura(self):
        respuesta = self.api.patch(f"{CLIENTES}{self.ana.pk}/", {"first_name": "X"}, format="json")
        self.assertEqual(respuesta.status_code, 405)


class DatosExtraDelClienteTests(_BaseClientesDelPanelTests):
    def test_total_registrados_no_cambia_con_la_busqueda(self):
        cuerpo = self.api.get(CLIENTES, {"q": "quispe"}).json()
        self.assertEqual((cuerpo["count"], cuerpo["total_registrados"]), (1, 3))

    def test_whatsapp_y_pedidos_entregados(self):
        for numero in range(3):
            crear_pedido(
                codigo=f"BJ-2026-01{numero}", estado=EstadoPedido.ENTREGADO, usuario_id=self.ana.pk
            )
        cuerpo = self.api.get(f"{CLIENTES}{self.ana.pk}/").json()
        self.assertEqual(cuerpo["enlace_whatsapp"], "https://wa.me/51987654321")
        self.assertEqual(cuerpo["pedidos_entregados"], 3)
        sin_telefono = self.api.get(f"{CLIENTES}{self.luis.pk}/").json()
        self.assertIsNone(sin_telefono["enlace_whatsapp"])
