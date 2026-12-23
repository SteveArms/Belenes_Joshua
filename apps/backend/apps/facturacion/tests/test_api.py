from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.carrito import services as carrito
from apps.carrito.services import ItemParaPedido
from apps.facturacion import services
from apps.facturacion.models import EstadoPedido, Pedido
from apps.facturacion.tests.fabricas import (
    CLIENTE,
    DIRECCION,
    NUMERO_WHATSAPP,
    configurar_tienda,
    crear_variante_con_stock,
)
from apps.inventario import services as inventario

Usuario = get_user_model()

FRONTEND = "http://localhost:3000"
CSRF = "/api/usuarios/csrf/"
LOGIN = "/api/usuarios/login/"
ITEMS = "/api/carrito/items/"
CONFIGURACION = "/api/facturacion/configuracion/"
COTIZACION = "/api/facturacion/cotizacion/"
PEDIDOS = "/api/facturacion/pedidos/"
MIS_PEDIDOS = "/api/facturacion/mis-pedidos/"
CLAVE = "Navidad-2026!"
RECOJO = {**CLIENTE, "metodo_entrega": "recojo_local"}


@override_settings(CSRF_TRUSTED_ORIGINS=[FRONTEND], ALLOWED_HOSTS=["localhost", "testserver"])
class BaseApiTests(TestCase):
    def setUp(self):
        cache.clear()
        configurar_tienda(direccion_local="Calle Dolores 328", horario_atencion="De 10 a 21")
        self.esfera = crear_variante_con_stock("Esfera roja", "19.90", "Nro 1", stock=5)
        self.client = self.nuevo_cliente()

    def nuevo_cliente(self):
        cliente = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN=FRONTEND)
        cliente.token_csrf = cliente.get(CSRF).cookies["csrftoken"].value
        return cliente

    def enviar(self, ruta, datos, cliente=None, csrf=True):
        cliente = cliente or self.client
        cabeceras = {"HTTP_X_CSRFTOKEN": cliente.token_csrf} if csrf else {}
        return cliente.post(ruta, datos, format="json", **cabeceras)

    def agregar(self, cantidad=2, cliente=None):
        datos = {"variante_id": self.esfera.pk, "cantidad": cantidad}
        self.assertEqual(self.enviar(ITEMS, datos, cliente).status_code, 201)

    def pedir(self, datos=None, cliente=None, **opciones):
        return self.enviar(PEDIDOS, datos or RECOJO, cliente, **opciones)

    def iniciar_sesion(self, email="ana@ejemplo.com", cliente=None):
        if not Usuario.objects.filter(email=email).exists():
            Usuario.objects.create_user(email=email, password=CLAVE)
        respuesta = self.enviar(LOGIN, {"email": email, "password": CLAVE}, cliente)
        self.assertEqual(respuesta.status_code, 200)
        return Usuario.objects.get(email=email)

    def assertError(self, respuesta, estado, codigo):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["error"], codigo)
        self.assertTrue(cuerpo["detalle"])
        return cuerpo


class ConfiguracionApiTests(BaseApiTests):
    def test_solo_expone_los_datos_publicos(self):
        respuesta = APIClient().get(CONFIGURACION)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            {
                "costo_envio_domicilio": "20.00",
                "direccion_local": "Calle Dolores 328",
                "horario_atencion": "De 10 a 21",
                "referencia_local": "",
                "horas_reserva": 48,
                "numero_whatsapp": NUMERO_WHATSAPP,
                "telefono_contacto": "",
                "email_contacto": "",
                "url_facebook": "",
                "url_instagram": "",
                "url_tiktok": "",
                "url_mapa_embed": "",
                "url_google_maps": "",
            },
        )

    def test_expone_los_datos_de_contacto(self):
        mapa = "https://www.google.com/maps/embed?pb=!1m18!1m12"
        configurar_tienda(
            telefono_contacto="(054) 123456",
            email_contacto="hola@belenesjoshua.pe",
            url_instagram="https://instagram.com/belenesjoshua",
            url_mapa_embed=mapa,
            url_google_maps="https://maps.app.goo.gl/QY6fuF6o6uwJv4Bt6",
        )
        datos = APIClient().get(CONFIGURACION).json()
        self.assertEqual(datos["url_google_maps"], "https://maps.app.goo.gl/QY6fuF6o6uwJv4Bt6")
        self.assertEqual(datos["telefono_contacto"], "(054) 123456")
        self.assertEqual(datos["email_contacto"], "hola@belenesjoshua.pe")
        self.assertEqual(datos["url_instagram"], "https://instagram.com/belenesjoshua")
        self.assertEqual(datos["url_mapa_embed"], mapa)

    def test_una_sesion_vencida_no_la_bloquea(self):
        cliente = APIClient()
        cliente.cookies["access"] = "token-vencido"
        self.assertEqual(cliente.get(CONFIGURACION).status_code, 200)


class CotizacionApiTests(BaseApiTests):
    def test_totales_por_metodo_de_entrega(self):
        self.agregar(2)
        respuesta = self.client.get(COTIZACION)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            {
                "subtotal": "39.80",
                "entregas": {
                    "recojo_local": {"costo_envio": "0.00", "total": "39.80"},
                    "envio_domicilio": {"costo_envio": "20.00", "total": "59.80"},
                },
            },
        )

    def test_sin_carrito(self):
        cuerpo = APIClient().get(COTIZACION).json()
        self.assertEqual(cuerpo["subtotal"], "0.00")
        self.assertEqual(cuerpo["entregas"]["envio_domicilio"]["total"], "20.00")

    def test_usa_el_carrito_del_usuario(self):
        self.iniciar_sesion()
        self.agregar(1)
        self.assertEqual(self.client.get(COTIZACION).json()["subtotal"], "19.90")


class CrearPedidoApiTests(BaseApiTests):
    def setUp(self):
        super().setUp()
        self.usuario = self.iniciar_sesion()

    def test_el_invitado_debe_iniciar_sesion(self):
        invitado = self.nuevo_cliente()
        self.agregar(cliente=invitado)
        self.assertError(self.pedir(cliente=invitado), 401, "no_autenticado")
        self.assertFalse(Pedido.objects.exists())
        self.assertEqual(inventario.obtener_stock(self.esfera.pk), 5)

    def test_como_usuario(self):
        self.agregar()
        respuesta = self.pedir()

        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        cuerpo = respuesta.json()
        pedido = Pedido.objects.get()
        self.assertEqual(cuerpo["codigo"], pedido.codigo)
        self.assertEqual(cuerpo["token_acceso"], str(pedido.token_acceso))
        self.assertEqual(cuerpo["estado"], "pendiente")
        self.assertEqual(cuerpo["total"], "39.80")
        self.assertEqual(cuerpo["costo_envio"], "0.00")
        self.assertEqual(cuerpo["lineas"][0]["nombre_variante"], "Nro 1")
        self.assertTrue(
            cuerpo["enlace_whatsapp"].startswith(f"https://wa.me/{NUMERO_WHATSAPP}?text=")
        )
        self.assertEqual(pedido.usuario_id, self.usuario.pk)
        self.assertEqual(inventario.obtener_stock(self.esfera.pk), 3)

    def test_como_usuario_con_envio(self):
        self.agregar()
        respuesta = self.pedir({**RECOJO, **DIRECCION, "metodo_entrega": "envio_domicilio"})

        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        self.assertEqual(respuesta.json()["total"], "59.80")
        self.assertEqual(Pedido.objects.get().usuario_id, self.usuario.pk)

    def test_el_carrito_de_invitado_pasa_a_la_cuenta_al_iniciar_sesion(self):
        cliente = self.nuevo_cliente()
        self.agregar(cliente=cliente)
        luis = self.iniciar_sesion("luis@ejemplo.com", cliente=cliente)
        respuesta = self.pedir(cliente=cliente)
        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        self.assertEqual(Pedido.objects.get().usuario_id, luis.pk)
        self.assertEqual(respuesta.cookies["carrito_id"]["max-age"], 0)

    def test_exige_csrf(self):
        self.agregar()
        self.assertEqual(self.pedir(csrf=False).status_code, 403)
        self.assertFalse(Pedido.objects.exists())

    def test_carrito_vacio(self):
        self.assertError(self.pedir(), 409, "carrito_vacio")

    def test_carrito_con_problemas(self):
        self.agregar(3)
        inventario.ajustar_stock(self.esfera.pk, 1, "Rotura")
        cuerpo = self.assertError(self.pedir(), 409, "carrito_con_problemas")
        self.assertEqual(cuerpo["problemas"][0]["variante_id"], self.esfera.pk)
        self.assertEqual(cuerpo["problemas"][0]["avisos"], ["stock_insuficiente"])
        self.assertEqual(cuerpo["problemas"][0]["cantidad_maxima"], 1)

    def test_datos_invalidos_por_campo(self):
        self.agregar()
        datos = {**CLIENTE, "telefono": "12345", "metodo_entrega": "envio_domicilio"}
        cuerpo = self.assertError(self.pedir(datos), 400, "datos_invalidos")
        self.assertEqual(set(cuerpo["campos"]), {"telefono", "direccion", "distrito", "referencia"})
        self.assertFalse(Pedido.objects.exists())

    def test_metodo_de_entrega_invalido(self):
        self.agregar()
        cuerpo = self.assertError(
            self.pedir({**CLIENTE, "metodo_entrega": "dron"}), 400, "datos_invalidos"
        )
        self.assertIn("metodo_entrega", cuerpo["campos"])

    def test_stock_insuficiente(self):
        self.agregar()
        items = [ItemParaPedido(self.esfera.pk, 9, Decimal("19.90"))]
        with mock.patch.object(carrito, "validar_para_checkout", return_value=items):
            cuerpo = self.assertError(self.pedir(), 409, "stock_insuficiente")
        self.assertEqual(cuerpo["faltantes"][0]["variante_id"], self.esfera.pk)

    def test_limite_de_pedidos_pendientes(self):
        configurar_tienda(max_pedidos_pendientes_por_telefono=1)
        self.agregar(1)
        self.assertEqual(self.pedir().status_code, 201)

        otro = self.nuevo_cliente()
        self.iniciar_sesion("luis@ejemplo.com", cliente=otro)
        self.agregar(1, cliente=otro)
        cuerpo = self.assertError(self.pedir(cliente=otro), 409, "limite_pedidos_pendientes")
        self.assertIn("Ya tienes un pedido pendiente de coordinar", cuerpo["detalle"])

    def test_limite_de_peticiones(self):
        respuestas = [self.pedir().status_code for _ in range(4)]
        self.assertEqual(respuestas[:3], [409, 409, 409])
        self.assertError(self.pedir(), 429, "demasiadas_solicitudes")


class PedidoPorTokenApiTests(BaseApiTests):
    def setUp(self):
        super().setUp()
        self.iniciar_sesion()
        self.agregar()
        self.creado = self.pedir().json()
        self.ruta = f"{PEDIDOS}{self.creado['codigo']}/"

    def test_con_el_token_correcto(self):
        respuesta = APIClient().get(self.ruta, {"t": self.creado["token_acceso"]})
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["codigo"], self.creado["codigo"])
        self.assertEqual(cuerpo["estado_nombre"], "Pendiente")
        self.assertIn("enlace_whatsapp", cuerpo)
        self.assertNotIn("token_acceso", cuerpo)

    def test_con_token_incorrecto_o_sin_token(self):
        cliente = APIClient()
        for parametros in ({"t": "00000000-0000-0000-0000-000000000000"}, {"t": "abc"}, {}):
            with self.subTest(parametros=parametros):
                self.assertError(cliente.get(self.ruta, parametros), 404, "no_encontrado")

    def test_el_token_de_un_pedido_no_abre_otro(self):
        otro = self.nuevo_cliente()
        self.iniciar_sesion("luis@ejemplo.com", cliente=otro)
        self.agregar(1, cliente=otro)
        segundo = self.pedir(cliente=otro).json()
        respuesta = APIClient().get(
            f"{PEDIDOS}{segundo['codigo']}/", {"t": self.creado["token_acceso"]}
        )
        self.assertEqual(respuesta.status_code, 404)

    def test_refleja_el_estado(self):
        pedido = Pedido.objects.get()
        services.cambiar_estado(pedido, EstadoPedido.CONFIRMADO, usuario_id=1)
        cuerpo = APIClient().get(self.ruta, {"t": self.creado["token_acceso"]}).json()
        self.assertEqual(cuerpo["estado"], "confirmado")


class MisPedidosApiTests(BaseApiTests):
    def test_solo_los_pendientes_traen_el_enlace_de_whatsapp(self):
        self.iniciar_sesion()
        self.agregar(1)
        self.pedir()
        services.cambiar_estado(Pedido.objects.get(), EstadoPedido.CONFIRMADO, usuario_id=1)
        self.assertIsNone(self.client.get(MIS_PEDIDOS).json()["results"][0]["enlace_whatsapp"])

    def test_exige_sesion(self):
        cliente = APIClient()
        self.assertError(cliente.get(MIS_PEDIDOS), 401, "no_autenticado")
        self.assertError(cliente.get(f"{MIS_PEDIDOS}BJ-2026-0001/"), 401, "no_autenticado")

    def test_cada_usuario_solo_ve_sus_pedidos(self):
        self.iniciar_sesion("ana@ejemplo.com")
        self.agregar(1)
        codigo_ana = self.pedir().json()["codigo"]

        luis = self.nuevo_cliente()
        self.iniciar_sesion("luis@ejemplo.com", cliente=luis)
        self.agregar(1, cliente=luis)
        codigo_luis = self.pedir({**RECOJO, "telefono": "912345678"}, cliente=luis).json()["codigo"]

        lista = self.client.get(MIS_PEDIDOS).json()
        self.assertEqual(lista["count"], 1)
        self.assertEqual(lista["results"][0]["codigo"], codigo_ana)
        self.assertEqual(lista["results"][0]["total"], "19.90")
        self.assertTrue(lista["results"][0]["enlace_whatsapp"].startswith("https://wa.me/"))

        self.assertEqual(self.client.get(f"{MIS_PEDIDOS}{codigo_ana}/").status_code, 200)
        self.assertError(self.client.get(f"{MIS_PEDIDOS}{codigo_luis}/"), 404, "no_encontrado")
        self.assertEqual(luis.get(f"{MIS_PEDIDOS}{codigo_luis}/").json()["codigo"], codigo_luis)
