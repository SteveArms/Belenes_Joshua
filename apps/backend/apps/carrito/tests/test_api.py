from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.carrito.models import Carrito, ItemCarrito
from apps.carrito.tests.fabricas import crear_carrito, crear_item
from apps.carrito.tests.test_services import crear_variante_con_stock, poner_stock
from apps.carrito.throttles import EscrituraCarritoThrottle

Usuario = get_user_model()

FRONTEND = "http://localhost:3000"
CARRITO = "/api/carrito/"
ITEMS = "/api/carrito/items/"
CSRF = "/api/usuarios/csrf/"
LOGIN = "/api/usuarios/login/"
CLAVE = "Navidad-2026!"


def ruta_item(item_id):
    return f"{ITEMS}{item_id}/"


@override_settings(CSRF_TRUSTED_ORIGINS=[FRONTEND], ALLOWED_HOSTS=["localhost", "testserver"])
class BaseApiCarritoTests(TestCase):
    """Simula un navegador en el frontend: cookies, CSRF y Origin como en producción."""

    def setUp(self):
        cache.clear()
        self.esfera = crear_variante_con_stock("Esfera roja", "20.00", stock=5)
        self.estrella = crear_variante_con_stock("Estrella dorada", "35.50")
        self.client = self.nuevo_cliente()

    def nuevo_cliente(self):
        cliente = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN=FRONTEND)
        cliente.token_csrf = cliente.get(CSRF).cookies["csrftoken"].value
        return cliente

    def enviar(self, metodo, ruta, datos=None, cliente=None, csrf=True):
        cliente = cliente or self.client
        cabeceras = {"HTTP_X_CSRFTOKEN": cliente.token_csrf} if csrf else {}
        return getattr(cliente, metodo)(ruta, datos, format="json", **cabeceras)

    def agregar(self, variante, cantidad=1, **opciones):
        return self.enviar(
            "post", ITEMS, {"variante_id": variante.pk, "cantidad": cantidad}, **opciones
        )

    def iniciar_sesion(self, email="ana@ejemplo.com", cliente=None):
        if not Usuario.objects.filter(email=email).exists():
            Usuario.objects.create_user(email=email, password=CLAVE)
        respuesta = self.enviar("post", LOGIN, {"email": email, "password": CLAVE}, cliente)
        self.assertEqual(respuesta.status_code, 200)
        return Usuario.objects.get(email=email)

    def assertError(self, respuesta, estado, codigo):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        self.assertEqual(respuesta.json()["error"], codigo)
        self.assertTrue(respuesta.json()["detalle"])
        return respuesta.json()


class InvitadoTests(BaseApiCarritoTests):
    def test_consultar_sin_carrito_no_crea_nada(self):
        respuesta = self.client.get(CARRITO)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            {"items": [], "total_unidades": 0, "subtotal": "0.00", "puede_continuar": True},
        )
        self.assertNotIn("carrito_id", respuesta.cookies)
        self.assertFalse(Carrito.objects.exists())

    def test_agregar_crea_el_carrito_y_la_cookie(self):
        respuesta = self.agregar(self.esfera, 2)

        self.assertEqual(respuesta.status_code, 201)
        cookie = respuesta.cookies["carrito_id"]
        self.assertEqual(cookie.value, str(Carrito.objects.get().token_invitado))
        self.assertTrue(cookie["httponly"])
        self.assertTrue(cookie["secure"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertEqual(cookie["path"], "/api/carrito/")
        self.assertEqual(cookie["max-age"], 30 * 24 * 60 * 60)

        datos = respuesta.json()
        self.assertEqual((datos["total_unidades"], datos["subtotal"]), (2, "40.00"))
        item = datos["items"][0]
        self.assertEqual(
            {clave: item[clave] for clave in ("producto_nombre", "variante_nombre", "cantidad")},
            {"producto_nombre": "Esfera roja", "variante_nombre": "Único", "cantidad": 2},
        )
        self.assertEqual((item["precio_actual"], item["avisos"]), ("20.00", []))
        self.assertEqual((item["producto_slug"], item["variante_slug"]), ("esfera-roja", "unico"))

    def test_las_siguientes_peticiones_usan_el_mismo_carrito(self):
        self.agregar(self.esfera)
        self.agregar(self.estrella)

        self.assertEqual(Carrito.objects.count(), 1)
        self.assertEqual(len(self.client.get(CARRITO).json()["items"]), 2)

    def test_actualizar_eliminar_y_vaciar(self):
        self.agregar(self.esfera)
        self.agregar(self.estrella)
        item = ItemCarrito.objects.get(variante_id=self.esfera.pk)

        respuesta = self.enviar("patch", ruta_item(item.pk), {"cantidad": 4})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["total_unidades"], 5)

        respuesta = self.enviar("delete", ruta_item(item.pk))
        self.assertEqual([i["variante_id"] for i in respuesta.json()["items"]], [self.estrella.pk])

        respuesta = self.enviar("delete", CARRITO)
        self.assertEqual((respuesta.status_code, respuesta.json()["items"]), (200, []))
        self.assertTrue(Carrito.objects.exists())

    def test_vaciar_sin_carrito_no_crea_nada(self):
        respuesta = self.enviar("delete", CARRITO)
        self.assertEqual((respuesta.status_code, respuesta.json()["items"]), (200, []))
        self.assertNotIn("carrito_id", respuesta.cookies)
        self.assertFalse(Carrito.objects.exists())

    def test_cookie_invalida_se_ignora(self):
        self.client.cookies["carrito_id"] = "no-es-un-uuid"
        self.assertEqual(self.client.get(CARRITO).json()["items"], [])
        self.assertEqual(self.agregar(self.esfera).status_code, 201)


class FusionTests(BaseApiCarritoTests):
    def test_al_iniciar_sesion_el_carrito_se_fusiona_al_consultar(self):
        self.agregar(self.esfera, 2)
        invitado = Carrito.objects.get()
        usuario = self.iniciar_sesion()
        crear_item(crear_carrito(usuario_id=usuario.pk), self.esfera.pk, cantidad=2)

        respuesta = self.client.get(CARRITO)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["items"][0]["cantidad"], 4)
        self.assertEqual(respuesta.cookies["carrito_id"].value, "")
        self.assertEqual(respuesta.cookies["carrito_id"]["max-age"], 0)
        self.assertFalse(Carrito.objects.filter(pk=invitado.pk).exists())
        self.assertEqual(Carrito.objects.get().usuario_id, usuario.pk)

    def test_la_fusion_respeta_el_stock(self):
        self.agregar(self.esfera, 4)
        usuario = self.iniciar_sesion()
        crear_item(crear_carrito(usuario_id=usuario.pk), self.esfera.pk, cantidad=3)

        self.assertEqual(self.client.get(CARRITO).json()["items"][0]["cantidad"], 5)

    def test_con_sesion_y_sin_cookie_agrega_al_carrito_del_usuario(self):
        usuario = self.iniciar_sesion()

        respuesta = self.agregar(self.estrella)

        self.assertEqual(respuesta.status_code, 201)
        self.assertNotIn("carrito_id", respuesta.cookies)
        self.assertEqual(Carrito.objects.get().usuario_id, usuario.pk)


class AislamientoTests(BaseApiCarritoTests):
    def setUp(self):
        super().setUp()
        self.ana = self.iniciar_sesion("ana@ejemplo.com")
        self.agregar(self.estrella)
        self.otro = self.nuevo_cliente()
        self.iniciar_sesion("luis@ejemplo.com", cliente=self.otro)
        self.agregar(self.esfera, cliente=self.otro)
        self.item_luis = ItemCarrito.objects.get(variante_id=self.esfera.pk)

    def test_cada_usuario_solo_ve_su_carrito(self):
        self.assertEqual(
            [i["variante_id"] for i in self.client.get(CARRITO).json()["items"]],
            [self.estrella.pk],
        )

    def test_no_puede_modificar_items_de_otro_carrito(self):
        for metodo, datos in (("patch", {"cantidad": 3}), ("delete", None)):
            with self.subTest(metodo=metodo):
                respuesta = self.enviar(metodo, ruta_item(self.item_luis.pk), datos)
                self.assertError(respuesta, 404, "item_no_encontrado")
        self.item_luis.refresh_from_db()
        self.assertEqual(self.item_luis.cantidad, 1)

    def test_un_invitado_tampoco(self):
        invitado = self.nuevo_cliente()
        self.agregar(self.esfera, cliente=invitado)
        respuesta = self.enviar("delete", ruta_item(self.item_luis.pk), cliente=invitado)
        self.assertError(respuesta, 404, "item_no_encontrado")
        self.assertTrue(ItemCarrito.objects.filter(pk=self.item_luis.pk).exists())

    def test_sin_carrito_el_item_tampoco_existe(self):
        invitado = self.nuevo_cliente()
        respuesta = self.enviar("patch", ruta_item(self.item_luis.pk), {"cantidad": 2}, invitado)
        self.assertError(respuesta, 404, "item_no_encontrado")
        self.assertNotIn("carrito_id", respuesta.cookies)


class CSRFTests(BaseApiCarritoTests):
    def assertRechazos(self):
        self.agregar(self.esfera)
        item = ItemCarrito.objects.get()
        for metodo, ruta, datos in (
            ("post", ITEMS, {"variante_id": self.estrella.pk, "cantidad": 1}),
            ("patch", ruta_item(item.pk), {"cantidad": 2}),
            ("delete", ruta_item(item.pk), None),
            ("delete", CARRITO, None),
        ):
            with self.subTest(metodo=metodo, ruta=ruta):
                respuesta = self.enviar(metodo, ruta, datos, csrf=False)
                self.assertError(respuesta, 403, "csrf_invalido")
        item.refresh_from_db()
        self.assertEqual((item.cantidad, ItemCarrito.objects.count()), (1, 1))

    def test_invitado_sin_csrf_se_rechaza(self):
        self.assertRechazos()

    def test_usuario_sin_csrf_se_rechaza(self):
        self.iniciar_sesion()
        self.assertRechazos()

    def test_origen_desconocido_se_rechaza(self):
        intruso = APIClient(enforce_csrf_checks=True, HTTP_ORIGIN="https://malicioso.example")
        intruso.token_csrf = self.client.token_csrf
        intruso.cookies["csrftoken"] = self.client.token_csrf
        self.assertError(self.agregar(self.esfera, cliente=intruso), 403, "csrf_invalido")

    def test_consultar_no_exige_csrf(self):
        self.assertEqual(APIClient(enforce_csrf_checks=True).get(CARRITO).status_code, 200)


class ErroresTests(BaseApiCarritoTests):
    def test_stock_insuficiente_con_la_cantidad_maxima(self):
        datos = self.assertError(self.agregar(self.esfera, 6), 409, "stock_insuficiente")
        self.assertEqual(datos["cantidad_maxima"], 5)
        self.assertIn("5 unidades", datos["detalle"])

    def test_sin_stock(self):
        poner_stock(self.esfera, 0)
        datos = self.assertError(self.agregar(self.esfera), 409, "stock_insuficiente")
        self.assertEqual(datos["cantidad_maxima"], 0)

    def test_stock_insuficiente_al_actualizar(self):
        self.agregar(self.esfera)
        item = ItemCarrito.objects.get()
        respuesta = self.enviar("patch", ruta_item(item.pk), {"cantidad": 9})
        self.assertEqual(
            self.assertError(respuesta, 409, "stock_insuficiente")["cantidad_maxima"], 5
        )

    def test_variante_no_disponible(self):
        self.esfera.activa = False
        self.esfera.save()
        for variante_id in (self.esfera.pk, 999_999):
            with self.subTest(variante_id=variante_id):
                respuesta = self.enviar("post", ITEMS, {"variante_id": variante_id, "cantidad": 1})
                self.assertError(respuesta, 404, "variante_no_disponible")

    def test_cantidad_invalida(self):
        for cantidad in (0, 11, -2):
            with self.subTest(cantidad=cantidad):
                datos = self.assertError(
                    self.agregar(self.estrella, cantidad), 400, "cantidad_invalida"
                )
                self.assertEqual(datos["cantidad_maxima"], 10)

    def test_item_no_encontrado(self):
        self.agregar(self.esfera)
        self.assertError(self.enviar("delete", ruta_item(999_999)), 404, "item_no_encontrado")

    def test_datos_mal_formados(self):
        datos = self.assertError(
            self.enviar("post", ITEMS, {"cantidad": "x"}), 400, "datos_invalidos"
        )
        self.assertEqual(set(datos["campos"]), {"variante_id", "cantidad"})

    def test_un_error_no_impide_la_fusion(self):
        self.agregar(self.esfera)
        self.iniciar_sesion()
        respuesta = self.agregar(self.esfera, 9)
        self.assertError(respuesta, 409, "stock_insuficiente")
        self.assertEqual(respuesta.cookies["carrito_id"]["max-age"], 0)
        self.assertEqual(Carrito.objects.get().usuario_id, Usuario.objects.get().pk)


class LimiteDeEscriturasTests(BaseApiCarritoTests):
    def test_limita_las_escrituras_pero_no_las_lecturas(self):
        with mock.patch.object(EscrituraCarritoThrottle, "rate", "3/min", create=True):
            for _ in range(3):
                self.assertEqual(self.agregar(self.estrella).status_code, 201)
            for _ in range(5):
                self.assertEqual(self.client.get(CARRITO).status_code, 200)

            respuesta = self.agregar(self.estrella)

        self.assertError(respuesta, 429, "demasiadas_solicitudes")
        self.assertIn("Retry-After", respuesta)
        self.assertEqual(ItemCarrito.objects.get().cantidad, 3)
