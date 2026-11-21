from django.test import TestCase

from apps.auditoria.models import RegistroAuditoria
from apps.facturacion import services as facturacion
from apps.facturacion.models import EstadoPedido, MetodoEntrega
from apps.facturacion.tests.fabricas import (
    CLIENTE,
    DIRECCION,
    configurar_tienda,
    crear_carrito_con,
    crear_linea,
    crear_pedido,
    crear_variante_con_stock,
)
from apps.panel.tests.utilidades import cliente_api, crear_personal

PEDIDOS = "/api/panel/pedidos/"


class ListadoDePedidosTests(TestCase):
    def setUp(self):
        crear_pedido(codigo="BJ-2026-0001", nombre_completo="Ana Quispe", telefono="987654321")
        crear_pedido(
            codigo="BJ-2026-0002",
            nombre_completo="Luis Rojas",
            telefono="912345678",
            estado=EstadoPedido.PAGADO,
        )
        crear_pedido(
            codigo="BJ-2026-0003",
            nombre_completo="Ana Torres",
            telefono="955555555",
            estado=EstadoPedido.CANCELADO,
        )
        self.api = cliente_api(crear_personal("pedidos"))

    def codigos(self, respuesta):
        return [pedido["codigo"] for pedido in respuesta.json()["results"]]

    def test_conteo_por_estado_para_los_chips(self):
        conteos = self.api.get(PEDIDOS).json()["conteos"]
        self.assertEqual(conteos["todos"], 3)
        self.assertEqual(conteos["pendiente"], 1)
        self.assertEqual(conteos["pagado"], 1)
        self.assertEqual(conteos["cancelado"], 1)
        self.assertEqual(conteos["entregado"], 0)

    def test_filtro_por_estado_no_cambia_los_conteos(self):
        cuerpo = self.api.get(PEDIDOS, {"estado": "pagado"}).json()
        self.assertEqual([p["codigo"] for p in cuerpo["results"]], ["BJ-2026-0002"])
        self.assertEqual(cuerpo["conteos"]["todos"], 3)

    def test_busqueda_por_codigo_cliente_o_telefono(self):
        self.assertEqual(self.codigos(self.api.get(PEDIDOS, {"q": "0002"})), ["BJ-2026-0002"])
        self.assertEqual(
            sorted(self.codigos(self.api.get(PEDIDOS, {"q": "ana"}))),
            ["BJ-2026-0001", "BJ-2026-0003"],
        )
        self.assertEqual(self.codigos(self.api.get(PEDIDOS, {"q": "912 345"})), ["BJ-2026-0002"])
        conteos = self.api.get(PEDIDOS, {"q": "ana"}).json()["conteos"]
        self.assertEqual(conteos["todos"], 2)

    def test_estado_invalido(self):
        self.assertEqual(self.api.get(PEDIDOS, {"estado": "perdido"}).status_code, 400)

    def test_paginacion(self):
        cuerpo = self.api.get(PEDIDOS, {"por_pagina": 2}).json()
        self.assertEqual(cuerpo["count"], 3)
        self.assertEqual(cuerpo["total_paginas"], 2)
        self.assertEqual(len(cuerpo["results"]), 2)


class DetalleYCambioDeEstadoTests(TestCase):
    def setUp(self):
        configurar_tienda()
        variante = crear_variante_con_stock("Esfera roja", precio="10.00", tamano="Nro 1")
        carrito = crear_carrito_con((variante, 2))
        self.pedido = facturacion.crear_pedido(
            carrito, {**CLIENTE, **DIRECCION}, MetodoEntrega.ENVIO_DOMICILIO
        )
        self.personal = crear_personal("pedidos")
        self.api = cliente_api(self.personal)
        self.url = f"{PEDIDOS}{self.pedido.codigo}/"

    def test_detalle_completo(self):
        cuerpo = self.api.get(self.url).json()
        self.assertEqual(cuerpo["nombre_completo"], CLIENTE["nombre_completo"])
        self.assertEqual(cuerpo["entrega"], "Av. Los Pinos 123, Miraflores")
        self.assertEqual(cuerpo["enlace_whatsapp"], "https://wa.me/51987654321")
        linea = cuerpo["lineas"][0]
        self.assertEqual(linea["nombre_producto"], "Esfera roja")
        self.assertEqual(linea["tamano"], "Nro 1")
        self.assertEqual((linea["cantidad"], linea["precio_unitario"]), (2, "10.00"))
        self.assertIn("imagen_url", linea)
        self.assertEqual(cuerpo["subtotal"], "20.00")
        self.assertEqual(cuerpo["historial"][0]["estado_nuevo"], "pendiente")
        self.assertEqual(
            cuerpo["transiciones_permitidas"],
            [
                {"estado": "confirmado", "nombre": "Confirmado", "requiere_motivo": False},
                {"estado": "cancelado", "nombre": "Cancelado", "requiere_motivo": False},
            ],
        )

    def test_recojo_en_el_local(self):
        pedido = crear_pedido(codigo="BJ-2026-0099")
        crear_linea(pedido)
        cuerpo = self.api.get(f"{PEDIDOS}BJ-2026-0099/").json()
        self.assertEqual(cuerpo["entrega"], "Recojo en el local")

    def test_pedido_inexistente(self):
        respuesta = self.api.get(f"{PEDIDOS}BJ-0000-0000/")
        self.assertEqual(respuesta.status_code, 404)

    def test_cambiar_estado_queda_en_historial_y_auditoria(self):
        respuesta = self.api.post(
            f"{self.url}estado/", {"estado": "confirmado"}, format="json", REMOTE_ADDR="10.1.1.1"
        )
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["estado"], "confirmado")
        self.assertEqual(cuerpo["historial"][-1]["cambiado_por"], self.personal.email)
        self.assertEqual(cuerpo["transiciones_permitidas"][0]["estado"], "pagado")
        registro = RegistroAuditoria.objects.get(accion="cambiar_estado")
        self.assertEqual(registro.usuario_id, self.personal.pk)
        self.assertEqual(registro.objeto_id, self.pedido.codigo)
        self.assertEqual(registro.datos_antes, {"estado": "pendiente"})
        self.assertEqual(registro.ip, "10.1.1.1")

    def test_cancelar_un_confirmado_exige_motivo(self):
        self.api.post(f"{self.url}estado/", {"estado": "confirmado"}, format="json")
        respuesta = self.api.post(f"{self.url}estado/", {"estado": "cancelado"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.json()["error"], "motivo_obligatorio")
        respuesta = self.api.post(
            f"{self.url}estado/",
            {"estado": "cancelado", "motivo": "El cliente desistió"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["motivo_cancelacion"], "El cliente desistió")

    def test_transicion_invalida(self):
        respuesta = self.api.post(f"{self.url}estado/", {"estado": "entregado"}, format="json")
        self.assertEqual(respuesta.status_code, 409)
        self.assertEqual(respuesta.json()["error"], "transicion_invalida")
        self.assertFalse(RegistroAuditoria.objects.filter(accion="cambiar_estado").exists())
