import uuid
from decimal import Decimal
from urllib.parse import unquote

from apps.facturacion import services
from apps.facturacion.excepciones import WhatsappNoConfigurado
from apps.facturacion.tests.fabricas import DIRECCION, NUMERO_WHATSAPP, configurar_tienda
from apps.facturacion.tests.test_crear_pedido import ENVIO, BasePedidoTests


class MensajeWhatsappTests(BasePedidoTests):
    def test_recojo_en_el_local(self):
        pedido = self.crear()
        mensaje = services.generar_mensaje_whatsapp(pedido)

        self.assertIn(pedido.codigo, mensaje)
        self.assertIn("Esfera roja - Tamaño Nro 1 x 2: S/ 39.80", mensaje)
        self.assertIn("Casa colonial - Tamaño Único x 1: S/ 45.00", mensaje)
        self.assertIn("Subtotal: S/ 84.80", mensaje)
        self.assertIn("Envío: Gratis - recojo en el local", mensaje)
        self.assertIn("Total: S/ 84.80", mensaje)
        self.assertIn("Nombre: Ana Quispe", mensaje)
        self.assertIn("Teléfono: 987654321", mensaje)
        self.assertIn("coordinar el pago", mensaje)
        self.assertNotIn("Dirección de envío", mensaje)

    def test_envio_a_domicilio(self):
        mensaje = services.generar_mensaje_whatsapp(self.crear(ENVIO, **DIRECCION))
        self.assertIn(
            "Envío: S/ 20.00 - envío a domicilio (puede variar según el distrito)", mensaje
        )
        self.assertIn("Total: S/ 104.80", mensaje)
        self.assertIn("Av. Los Pinos 123, Miraflores", mensaje)
        self.assertIn("Referencia: Frente al parque", mensaje)

    def test_agrega_el_mensaje_adicional(self):
        configurar_tienda(mensaje_adicional_whatsapp="Atendemos hasta el 24 de diciembre.")
        mensaje = services.generar_mensaje_whatsapp(self.crear())
        self.assertTrue(mensaje.endswith("Atendemos hasta el 24 de diciembre."))

    def test_enlace(self):
        pedido = self.crear()
        enlace = services.generar_enlace_whatsapp(pedido)
        prefijo = f"https://wa.me/{NUMERO_WHATSAPP}?text="
        self.assertTrue(enlace.startswith(prefijo))
        self.assertNotIn(" ", enlace)
        self.assertEqual(
            unquote(enlace.removeprefix(prefijo)), services.generar_mensaje_whatsapp(pedido)
        )

    def test_obtener_enlace_devuelve_none_sin_numero(self):
        pedido = self.crear()
        self.assertTrue(services.obtener_enlace_whatsapp(pedido).startswith("https://wa.me/"))
        configuracion = services.obtener_configuracion()
        configuracion.numero_whatsapp = ""
        configuracion.save()
        self.assertIsNone(services.obtener_enlace_whatsapp(pedido))

    def test_enlace_sin_numero_configurado(self):
        pedido = self.crear()
        configurar_tienda()
        configuracion = services.obtener_configuracion()
        configuracion.numero_whatsapp = ""
        configuracion.save()
        with self.assertRaises(WhatsappNoConfigurado):
            services.generar_enlace_whatsapp(pedido)


class ConsultasTests(BasePedidoTests):
    def test_por_codigo_y_token(self):
        pedido = self.crear()
        encontrado = services.obtener_pedido_por_codigo_y_token(pedido.codigo, pedido.token_acceso)
        self.assertEqual(encontrado, pedido)
        self.assertEqual(
            services.obtener_pedido_por_codigo_y_token(pedido.codigo, str(pedido.token_acceso)),
            pedido,
        )
        self.assertIsNone(services.obtener_pedido_por_codigo_y_token(pedido.codigo, uuid.uuid4()))
        self.assertIsNone(services.obtener_pedido_por_codigo_y_token(pedido.codigo, "no-es-uuid"))
        self.assertIsNone(services.obtener_pedido_por_codigo_y_token(pedido.codigo, None))

    def test_pedidos_del_usuario(self):
        pedido = self.crear()
        self.assertEqual(list(services.listar_pedidos_de_usuario(7)), [pedido])
        self.assertEqual(list(services.listar_pedidos_de_usuario(8)), [])
        self.assertEqual(services.obtener_pedido_de_usuario(7, pedido.codigo), pedido)
        self.assertIsNone(services.obtener_pedido_de_usuario(8, pedido.codigo))


class CotizacionTests(BasePedidoTests):
    def test_cotiza_cada_metodo_con_la_configuracion(self):
        configurar_tienda(costo_envio_domicilio=Decimal("25.00"))
        cotizacion = services.cotizar_carrito(self.carrito)
        self.assertEqual(cotizacion["subtotal"], Decimal("84.80"))
        self.assertEqual(
            cotizacion["entregas"],
            {
                "recojo_local": {"costo_envio": Decimal("0.00"), "total": Decimal("84.80")},
                "envio_domicilio": {"costo_envio": Decimal("25.00"), "total": Decimal("109.80")},
            },
        )

    def test_sin_carrito_el_subtotal_es_cero(self):
        self.assertEqual(services.cotizar_carrito(None)["subtotal"], Decimal("0.00"))
