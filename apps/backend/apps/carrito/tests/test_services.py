import uuid
from datetime import timedelta
from decimal import Decimal

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.carrito import services
from apps.carrito.excepciones import (
    CantidadInvalida,
    CarritoNoActivo,
    CarritoNoValido,
    CarritoVacio,
    ItemNoEncontrado,
    StockInsuficiente,
    VarianteNoDisponible,
)
from apps.carrito.models import Carrito, EstadoCarrito, ItemCarrito
from apps.carrito.tests.fabricas import crear_carrito, crear_item
from apps.catalogo.tests.fabricas import crear_imagen, crear_producto
from apps.inventario import services as inventario


def poner_stock(variante, cantidad):
    inventario.ajustar_stock(variante.pk, cantidad, "Prueba")


def crear_variante_con_stock(nombre, precio="20.00", stock=50):
    variante = crear_producto(nombre=nombre, precio=precio).variantes.get()
    poner_stock(variante, stock)
    return variante


class BaseCarritoTests(TestCase):
    def setUp(self):
        self.esfera = crear_variante_con_stock("Esfera roja", "20.00")
        self.estrella = crear_variante_con_stock("Estrella dorada", "35.50")
        self.carrito = crear_carrito(usuario_id=7)

    def item(self, variante):
        return ItemCarrito.objects.get(carrito=self.carrito, variante_id=variante.pk)


class ObtenerOCrearCarritoTests(TestCase):
    def test_usuario_reutiliza_su_carrito_activo(self):
        carrito = services.obtener_o_crear_carrito(usuario_id=7)
        self.assertEqual(services.obtener_o_crear_carrito(usuario_id=7), carrito)
        self.assertIsNone(carrito.token_invitado)

    def test_usuario_con_carrito_convertido_recibe_uno_nuevo(self):
        viejo = crear_carrito(usuario_id=7, estado=EstadoCarrito.CONVERTIDO)
        self.assertNotEqual(services.obtener_o_crear_carrito(usuario_id=7), viejo)

    def test_invitado_sin_token_recibe_uno_nuevo(self):
        carrito = services.obtener_o_crear_carrito()
        self.assertIsNotNone(carrito.token_invitado)
        self.assertEqual(
            services.obtener_o_crear_carrito(token_invitado=carrito.token_invitado), carrito
        )

    def test_token_desconocido_no_se_acepta(self):
        token = uuid.uuid4()
        carrito = services.obtener_o_crear_carrito(token_invitado=token)
        self.assertNotEqual(carrito.token_invitado, token)

    def test_invitado_que_vuelve_recupera_su_carrito_abandonado(self):
        abandonado = crear_carrito(estado=EstadoCarrito.ABANDONADO)
        carrito = services.obtener_o_crear_carrito(token_invitado=abandonado.token_invitado)
        self.assertEqual(carrito, abandonado)
        self.assertEqual(carrito.estado, EstadoCarrito.ACTIVO)


class ObtenerCarritoTests(TestCase):
    def test_no_crea_nada(self):
        self.assertIsNone(services.obtener_carrito(usuario_id=7))
        self.assertIsNone(services.obtener_carrito(token_invitado=uuid.uuid4()))
        self.assertIsNone(services.obtener_carrito())
        self.assertFalse(Carrito.objects.exists())

    def test_devuelve_el_activo_o_el_abandonado_del_invitado(self):
        de_usuario = crear_carrito(usuario_id=7)
        abandonado = crear_carrito(estado=EstadoCarrito.ABANDONADO)
        convertido = crear_carrito(estado=EstadoCarrito.CONVERTIDO)

        self.assertEqual(services.obtener_carrito(usuario_id=7), de_usuario)
        self.assertEqual(
            services.obtener_carrito(token_invitado=abandonado.token_invitado), abandonado
        )
        self.assertIsNone(services.obtener_carrito(token_invitado=convertido.token_invitado))
        abandonado.refresh_from_db()
        self.assertEqual(abandonado.estado, EstadoCarrito.ABANDONADO)


class AgregarItemTests(BaseCarritoTests):
    def test_agrega_con_el_precio_actual(self):
        item = services.agregar_item(self.carrito, self.esfera.pk, 2)
        self.assertEqual((item.cantidad, item.precio_al_agregar), (2, Decimal("20.00")))

    def test_la_misma_variante_suma_la_cantidad(self):
        services.agregar_item(self.carrito, self.esfera.pk, 2)
        services.agregar_item(self.carrito, self.esfera.pk, 3)
        self.assertEqual(self.item(self.esfera).cantidad, 5)
        self.assertEqual(self.carrito.items.count(), 1)

    def test_volver_a_agregar_actualiza_el_precio(self):
        services.agregar_item(self.carrito, self.esfera.pk, 1)
        self.esfera.precio = Decimal("25.00")
        self.esfera.save()
        services.agregar_item(self.carrito, self.esfera.pk, 1)
        self.assertEqual(self.item(self.esfera).precio_al_agregar, Decimal("25.00"))

    def test_no_pasa_de_10_unidades(self):
        services.agregar_item(self.carrito, self.esfera.pk, 8)
        with self.assertRaises(CantidadInvalida) as error:
            services.agregar_item(self.carrito, self.esfera.pk, 3)
        self.assertEqual(error.exception.maximo, 10)
        self.assertEqual(self.item(self.esfera).cantidad, 8)

    def test_cantidades_fuera_de_rango(self):
        for cantidad in (0, -1, 11, 2.5, "3", True):
            with self.subTest(cantidad=cantidad), self.assertRaises(CantidadInvalida):
                services.agregar_item(self.carrito, self.esfera.pk, cantidad)
        self.assertFalse(self.carrito.items.exists())

    def test_no_pasa_del_stock_disponible(self):
        poner_stock(self.esfera, 4)
        services.agregar_item(self.carrito, self.esfera.pk, 3)
        with self.assertRaises(StockInsuficiente) as error:
            services.agregar_item(self.carrito, self.esfera.pk, 2)
        self.assertEqual((error.exception.pedido, error.exception.disponible), (5, 4))
        self.assertEqual(self.item(self.esfera).cantidad, 3)

    def test_las_reservas_descuentan_del_stock_disponible(self):
        poner_stock(self.esfera, 4)
        inventario.reservar_stock([(self.esfera.pk, 3)], "pedido-1")
        with self.assertRaises(StockInsuficiente):
            services.agregar_item(self.carrito, self.esfera.pk, 2)

    def test_variante_sin_stock_registrado(self):
        sin_stock = crear_producto(nombre="Sin registro").variantes.get()
        with self.assertRaises(StockInsuficiente):
            services.agregar_item(self.carrito, sin_stock.pk, 1)

    def test_variante_inactiva_o_inexistente_se_rechaza(self):
        self.esfera.activa = False
        self.esfera.save()
        oculta = crear_variante_con_stock("Producto oculto")
        oculta.producto.activo = False
        oculta.producto.save()
        for variante_id in (self.esfera.pk, oculta.pk, 999_999):
            with self.subTest(variante_id=variante_id), self.assertRaises(VarianteNoDisponible):
                services.agregar_item(self.carrito, variante_id, 1)

    def test_carrito_convertido_no_se_modifica(self):
        services.marcar_como_convertido(self.carrito.pk)
        with self.assertRaises(CarritoNoActivo):
            services.agregar_item(self.carrito, self.esfera.pk, 1)


class ModificarItemsTests(BaseCarritoTests):
    def setUp(self):
        super().setUp()
        self.item_esfera = services.agregar_item(self.carrito, self.esfera.pk, 2)
        services.agregar_item(self.carrito, self.estrella.pk, 1)

    def test_actualizar_cantidad(self):
        services.actualizar_cantidad(self.carrito, self.item_esfera.pk, 6)
        self.assertEqual(self.item(self.esfera).cantidad, 6)

    def test_actualizar_respeta_limites(self):
        poner_stock(self.esfera, 3)
        with self.assertRaises(StockInsuficiente):
            services.actualizar_cantidad(self.carrito, self.item_esfera.pk, 4)
        for cantidad in (0, 11):
            with self.subTest(cantidad=cantidad), self.assertRaises(CantidadInvalida):
                services.actualizar_cantidad(self.carrito, self.item_esfera.pk, cantidad)
        self.assertEqual(self.item(self.esfera).cantidad, 2)

    def test_actualizar_variante_desactivada_se_rechaza(self):
        self.esfera.activa = False
        self.esfera.save()
        with self.assertRaises(VarianteNoDisponible):
            services.actualizar_cantidad(self.carrito, self.item_esfera.pk, 1)

    def test_item_de_otro_carrito_no_se_encuentra(self):
        ajeno = crear_item(crear_carrito(), self.esfera.pk)
        with self.assertRaises(ItemNoEncontrado):
            services.actualizar_cantidad(self.carrito, ajeno.pk, 1)
        with self.assertRaises(ItemNoEncontrado):
            services.eliminar_item(self.carrito, ajeno.pk)
        self.assertTrue(ItemCarrito.objects.filter(pk=ajeno.pk).exists())

    def test_eliminar_item(self):
        services.eliminar_item(self.carrito, self.item_esfera.pk)
        self.assertEqual(
            list(self.carrito.items.values_list("variante_id", flat=True)), [self.estrella.pk]
        )

    def test_vaciar_carrito(self):
        services.vaciar_carrito(self.carrito)
        self.assertFalse(self.carrito.items.exists())
        self.assertTrue(Carrito.objects.filter(pk=self.carrito.pk).exists())

    def test_cada_cambio_actualiza_la_fecha_del_carrito(self):
        antes = timezone.now() - timedelta(days=40)
        Carrito.objects.filter(pk=self.carrito.pk).update(fecha_actualizacion=antes)
        services.eliminar_item(self.carrito, self.item_esfera.pk)
        self.carrito.refresh_from_db()
        self.assertGreater(self.carrito.fecha_actualizacion, antes)


class ResumenTests(BaseCarritoTests):
    def test_resumen_con_datos_del_catalogo_y_totales(self):
        crear_imagen(self.esfera.producto, "esfera.jpg", es_principal=True)
        services.agregar_item(self.carrito, self.esfera.pk, 2)
        services.agregar_item(self.carrito, self.estrella.pk, 3)

        resumen = services.obtener_resumen(self.carrito)

        esfera, estrella = resumen.items
        self.assertEqual(
            (esfera.producto_nombre, esfera.producto_slug, esfera.variante_nombre),
            ("Esfera roja", "esfera-roja", "Único"),
        )
        self.assertIn("esfera.jpg", esfera.imagen.url)
        self.assertIsNone(estrella.imagen)
        self.assertEqual(esfera.subtotal, Decimal("40.00"))
        self.assertEqual(estrella.subtotal, Decimal("106.50"))
        self.assertEqual((esfera.avisos, esfera.cantidad_maxima), ((), 10))
        self.assertEqual(resumen.total_unidades, 5)
        self.assertEqual(resumen.subtotal, Decimal("146.50"))
        self.assertTrue(resumen.puede_continuar)

    def test_sin_carrito_devuelve_uno_vacio(self):
        with self.assertNumQueries(0):
            resumen = services.obtener_resumen(None)
        self.assertEqual((resumen.carrito_id, resumen.items, resumen.subtotal), (None, (), 0))
        self.assertTrue(resumen.puede_continuar)

    def test_carrito_vacio(self):
        with self.assertNumQueries(1):
            resumen = services.obtener_resumen(self.carrito)
        self.assertEqual((resumen.items, resumen.total_unidades), ((), 0))
        self.assertEqual(resumen.subtotal, Decimal("0.00"))
        self.assertTrue(resumen.puede_continuar)

    def test_detecta_cambio_de_precio_sin_bloquear(self):
        services.agregar_item(self.carrito, self.esfera.pk, 2)
        self.esfera.precio = Decimal("18.00")
        self.esfera.save()

        resumen = services.obtener_resumen(self.carrito)

        item = resumen.items[0]
        self.assertEqual(item.avisos, ("precio_cambio",))
        self.assertEqual((item.precio_actual, item.precio_al_agregar), (Decimal("18.00"), 20))
        self.assertEqual(resumen.subtotal, Decimal("36.00"))
        self.assertTrue(resumen.puede_continuar)

    def test_detecta_stock_insuficiente_y_sin_stock(self):
        services.agregar_item(self.carrito, self.esfera.pk, 5)
        services.agregar_item(self.carrito, self.estrella.pk, 2)
        poner_stock(self.esfera, 3)
        poner_stock(self.estrella, 0)

        resumen = services.obtener_resumen(self.carrito)

        esfera, estrella = resumen.items
        self.assertEqual((esfera.avisos, esfera.cantidad_maxima), (("stock_insuficiente",), 3))
        self.assertEqual((estrella.avisos, estrella.cantidad_maxima), (("sin_stock",), 0))
        self.assertFalse(resumen.puede_continuar)

    def test_detecta_variante_desactivada_despues_de_agregarla(self):
        services.agregar_item(self.carrito, self.esfera.pk, 2)
        services.agregar_item(self.carrito, self.estrella.pk, 1)
        self.esfera.activa = False
        self.esfera.save()

        resumen = services.obtener_resumen(self.carrito)

        esfera = resumen.items[0]
        self.assertEqual(esfera.avisos, ("variante_no_disponible",))
        self.assertEqual(esfera.producto_nombre, "Esfera roja")
        self.assertIsNone(esfera.precio_actual)
        self.assertEqual((esfera.subtotal, esfera.cantidad_maxima), (0, 0))
        self.assertEqual((resumen.total_unidades, resumen.subtotal), (1, Decimal("35.50")))
        self.assertFalse(resumen.puede_continuar)

    def test_variante_borrada_del_catalogo(self):
        crear_item(self.carrito, 999_999)
        item = services.obtener_resumen(self.carrito).items[0]
        self.assertEqual((item.avisos, item.producto_nombre), (("variante_no_disponible",), ""))

    def test_las_consultas_no_crecen_con_los_items(self):
        def consultas_con(cantidad_items):
            carrito = crear_carrito()
            for indice in range(cantidad_items):
                variante = crear_variante_con_stock(f"Adorno {cantidad_items}-{indice}")
                crear_imagen(variante.producto, f"adorno-{cantidad_items}-{indice}.jpg")
                crear_item(carrito, variante.pk)
            with CaptureQueriesContext(connection) as contexto:
                services.obtener_resumen(carrito)
            return len(contexto.captured_queries)

        self.assertEqual(consultas_con(1), 5)
        self.assertEqual(consultas_con(8), 5)


class FusionarCarritosTests(BaseCarritoTests):
    def setUp(self):
        super().setUp()
        self.invitado = crear_carrito()

    def fusionar(self):
        return services.fusionar_carritos(self.invitado.token_invitado, 7)

    def test_mueve_items_y_borra_el_carrito_de_invitado(self):
        crear_item(self.invitado, self.esfera.pk, cantidad=2, precio="19.00")

        carrito = self.fusionar()

        self.assertEqual(carrito, self.carrito)
        self.assertEqual(
            (self.item(self.esfera).cantidad, self.item(self.esfera).precio_al_agregar),
            (2, Decimal("19.00")),
        )
        self.assertFalse(Carrito.objects.filter(pk=self.invitado.pk).exists())

    def test_suma_cantidades_sin_pasar_de_10(self):
        crear_item(self.carrito, self.esfera.pk, cantidad=7)
        crear_item(self.invitado, self.esfera.pk, cantidad=6)
        self.fusionar()
        self.assertEqual(self.item(self.esfera).cantidad, 10)

    def test_suma_cantidades_sin_pasar_del_stock(self):
        poner_stock(self.esfera, 5)
        crear_item(self.carrito, self.esfera.pk, cantidad=2)
        crear_item(self.invitado, self.esfera.pk, cantidad=4)
        self.fusionar()
        self.assertEqual(self.item(self.esfera).cantidad, 5)

    def test_no_reduce_lo_que_el_usuario_ya_tenia(self):
        poner_stock(self.esfera, 2)
        crear_item(self.carrito, self.esfera.pk, cantidad=3)
        crear_item(self.invitado, self.esfera.pk, cantidad=4)
        poner_stock(self.estrella, 0)
        crear_item(self.invitado, self.estrella.pk, cantidad=2)

        self.fusionar()

        self.assertEqual(self.item(self.esfera).cantidad, 3)
        self.assertEqual(self.item(self.estrella).cantidad, 1)
        self.assertFalse(services.obtener_resumen(self.carrito).puede_continuar)

    def test_crea_el_carrito_del_usuario_si_no_tiene(self):
        crear_item(self.invitado, self.esfera.pk, cantidad=1)
        carrito = services.fusionar_carritos(self.invitado.token_invitado, 8)
        self.assertEqual((carrito.usuario_id, carrito.items.count()), (8, 1))

    def test_tambien_fusiona_el_carrito_de_invitado_abandonado(self):
        Carrito.objects.filter(pk=self.invitado.pk).update(estado=EstadoCarrito.ABANDONADO)
        crear_item(self.invitado, self.esfera.pk, cantidad=2)
        self.fusionar()
        self.assertEqual(self.item(self.esfera).cantidad, 2)
        self.assertFalse(Carrito.objects.filter(pk=self.invitado.pk).exists())

    def test_sin_carrito_de_invitado_devuelve_el_del_usuario(self):
        self.assertEqual(services.fusionar_carritos(uuid.uuid4(), 7), self.carrito)


class ValidarParaCheckoutTests(BaseCarritoTests):
    def test_devuelve_los_items_con_el_precio_actual(self):
        services.agregar_item(self.carrito, self.esfera.pk, 2)
        services.agregar_item(self.carrito, self.estrella.pk, 1)
        self.esfera.precio = Decimal("22.00")
        self.esfera.save()

        items = services.validar_para_checkout(self.carrito)

        self.assertEqual(
            items,
            [(self.esfera.pk, 2, Decimal("22.00")), (self.estrella.pk, 1, Decimal("35.50"))],
        )
        self.assertEqual(items[0].precio_actual, Decimal("22.00"))

    def test_falla_con_los_problemas_encontrados(self):
        item = services.agregar_item(self.carrito, self.esfera.pk, 4)
        services.agregar_item(self.carrito, self.estrella.pk, 1)
        poner_stock(self.esfera, 1)

        with self.assertRaises(CarritoNoValido) as error:
            services.validar_para_checkout(self.carrito)

        self.assertEqual(
            error.exception.problemas,
            [
                {
                    "item_id": item.pk,
                    "variante_id": self.esfera.pk,
                    "avisos": ["stock_insuficiente"],
                    "cantidad_maxima": 1,
                }
            ],
        )

    def test_carrito_vacio_o_inexistente(self):
        with self.assertRaises(CarritoVacio):
            services.validar_para_checkout(self.carrito)
        with self.assertRaises(CarritoVacio):
            services.validar_para_checkout(None)

    def test_carrito_de_invitado(self):
        invitado = crear_carrito()
        services.agregar_item(invitado, self.esfera.pk, 1)
        self.assertEqual(
            services.validar_para_checkout(invitado), [(self.esfera.pk, 1, Decimal("20.00"))]
        )

    def test_carrito_ya_convertido(self):
        services.agregar_item(self.carrito, self.esfera.pk, 1)
        services.marcar_como_convertido(self.carrito.pk)
        self.carrito.refresh_from_db()
        with self.assertRaises(CarritoNoActivo):
            services.validar_para_checkout(self.carrito)


class MarcarComoConvertidoTests(BaseCarritoTests):
    def test_marca_y_no_admite_repetirlo(self):
        services.marcar_como_convertido(self.carrito.pk)
        self.carrito.refresh_from_db()
        self.assertEqual(self.carrito.estado, EstadoCarrito.CONVERTIDO)
        with self.assertRaises(CarritoNoActivo):
            services.marcar_como_convertido(self.carrito.pk)
        with self.assertRaises(CarritoNoActivo):
            services.marcar_como_convertido(999_999)

    def test_el_usuario_puede_abrir_otro_carrito(self):
        services.marcar_como_convertido(self.carrito.pk)
        nuevo = services.obtener_o_crear_carrito(usuario_id=7)
        self.assertNotEqual(nuevo, self.carrito)


class ObtenerCarritoParaCheckoutTests(BaseCarritoTests):
    def test_del_usuario(self):
        self.assertEqual(services.obtener_carrito_para_checkout(usuario_id=7), self.carrito)
        self.assertIsNone(services.obtener_carrito_para_checkout(usuario_id=8))

    def test_del_invitado_reactiva_el_abandonado(self):
        invitado = crear_carrito(estado=EstadoCarrito.ABANDONADO)
        carrito = services.obtener_carrito_para_checkout(token_invitado=invitado.token_invitado)
        self.assertEqual(carrito, invitado)
        self.assertEqual(carrito.estado, EstadoCarrito.ACTIVO)

    def test_sin_carrito(self):
        self.assertIsNone(services.obtener_carrito_para_checkout(token_invitado=uuid.uuid4()))
        self.assertIsNone(services.obtener_carrito_para_checkout())

    def test_con_sesion_fusiona_el_de_invitado(self):
        invitado = crear_carrito()
        crear_item(invitado, self.esfera.pk, cantidad=2)
        carrito = services.obtener_carrito_para_checkout(
            usuario_id=7, token_invitado=invitado.token_invitado
        )
        self.assertEqual(carrito, self.carrito)
        self.assertEqual(carrito.items.get().cantidad, 2)
        self.assertFalse(Carrito.objects.filter(pk=invitado.pk).exists())
