import threading
from decimal import Decimal
from unittest import mock

from django import forms
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.test import TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from apps.facturacion.models import (
    ConfiguracionTienda,
    CorrelativoPedido,
    EstadoPedido,
    HistorialEstadoPedido,
    MetodoEntrega,
    Pedido,
)
from apps.facturacion.tests.fabricas import crear_linea, crear_pedido

ENVIO = {
    "metodo_entrega": MetodoEntrega.ENVIO_DOMICILIO,
    "direccion": "Av. Los Pinos 123",
    "distrito": "Miraflores",
    "referencia": "Frente al parque",
    "costo_envio": Decimal("20.00"),
    "total": Decimal("59.80"),
}


class ConfiguracionTiendaTests(TestCase):
    def test_la_migracion_crea_los_valores_por_defecto(self):
        configuracion = ConfiguracionTienda.objects.get()
        self.assertEqual(configuracion.pk, 1)
        self.assertEqual(configuracion.costo_envio_domicilio, Decimal("20.00"))
        self.assertEqual(configuracion.horas_reserva, 48)
        self.assertEqual(configuracion.max_pedidos_pendientes_por_telefono, 3)

    def test_siempre_hay_un_solo_registro(self):
        ConfiguracionTienda(numero_whatsapp="51987654321").save()
        self.assertEqual(ConfiguracionTienda.objects.count(), 1)

    def test_no_se_puede_eliminar(self):
        with self.assertRaises(ValidationError):
            ConfiguracionTienda.objects.get().delete()

    def test_valida_el_numero_de_whatsapp(self):
        configuracion = ConfiguracionTienda.objects.get()
        configuracion.numero_whatsapp = "+51 987 654 321"
        with self.assertRaises(ValidationError) as error:
            configuracion.full_clean()
        self.assertIn("numero_whatsapp", error.exception.message_dict)

    def test_los_datos_de_contacto_son_opcionales(self):
        ConfiguracionTienda.objects.get().full_clean(
            exclude=["numero_whatsapp", "direccion_local", "horario_atencion", "referencia_local"]
        )

    def test_el_mapa_debe_ser_un_enlace_de_insercion_de_google_maps(self):
        configuracion = ConfiguracionTienda.objects.get()
        for url in ("https://maps.app.goo.gl/abc123", "http://www.google.com/maps/embed?pb=1"):
            configuracion.url_mapa_embed = url
            with self.subTest(url=url), self.assertRaises(ValidationError) as error:
                configuracion.full_clean()
            self.assertIn("url_mapa_embed", error.exception.message_dict)

        configuracion.url_mapa_embed = "https://www.google.com/maps/embed?pb=!1m18!1m12"
        configuracion.full_clean(
            exclude=["numero_whatsapp", "direccion_local", "horario_atencion", "referencia_local"]
        )

    def test_el_formulario_explica_que_enlace_de_mapa_falta(self):
        class Formulario(forms.ModelForm):
            class Meta:
                model = ConfiguracionTienda
                fields = ["url_mapa_embed"]

        formulario = Formulario(
            {"url_mapa_embed": "https://ejemplo.com/mapa"},
            instance=ConfiguracionTienda.objects.get(),
        )
        self.assertFalse(formulario.is_valid())
        self.assertIn("Insertar un mapa", formulario.errors["url_mapa_embed"][0])

    def test_el_enlace_de_google_maps_acepta_los_enlaces_de_compartir(self):
        configuracion = ConfiguracionTienda.objects.get()
        for url in (
            "https://maps.app.goo.gl/QY6fuF6o6uwJv4Bt6",
            "https://goo.gl/maps/abc123",
            "https://www.google.com/maps/place/Belenes+Joshua/@-16.42,-71.52,17z",
            "https://www.google.com.pe/maps?q=-16.422482,-71.525085",
            "https://maps.google.com/?q=-16.422482,-71.525085",
        ):
            configuracion.url_google_maps = url
            with self.subTest(url=url):
                configuracion.full_clean(
                    exclude=[
                        "numero_whatsapp",
                        "direccion_local",
                        "horario_atencion",
                        "referencia_local",
                    ]
                )

    def test_el_enlace_de_google_maps_rechaza_otros_enlaces(self):
        configuracion = ConfiguracionTienda.objects.get()
        for url in (
            "https://www.google.com/maps/embed?pb=!1m18!1m12",
            "http://maps.app.goo.gl/abc123",
            "https://ejemplo.com/maps",
            "https://www.google.com.ejemplo.com/maps",
        ):
            configuracion.url_google_maps = url
            with self.subTest(url=url), self.assertRaises(ValidationError) as error:
                configuracion.full_clean()
            self.assertIn("url_google_maps", error.exception.message_dict)

    def test_el_formulario_explica_que_enlace_de_google_maps_falta(self):
        class Formulario(forms.ModelForm):
            class Meta:
                model = ConfiguracionTienda
                fields = ["url_google_maps"]

        formulario = Formulario(
            {"url_google_maps": "https://www.google.com/maps/embed?pb=!1m18"},
            instance=ConfiguracionTienda.objects.get(),
        )
        self.assertFalse(formulario.is_valid())
        self.assertIn("Copiar enlace", formulario.errors["url_google_maps"][0])

    @override_settings(
        FRONTEND_REVALIDACION_URL="http://frontend/api/revalidar", REVALIDACION_SECRETO="s"
    )
    def test_guardar_revalida_la_cache_del_frontend(self):
        with (
            mock.patch("apps.core.revalidacion.threading.Thread") as hilo,
            self.captureOnCommitCallbacks(execute=True),
        ):
            ConfiguracionTienda.objects.get().save()
        self.assertEqual(
            hilo.call_args.kwargs["args"], ("http://frontend/api/revalidar", "s", ["configuracion"])
        )

    def test_valida_el_telefono_de_contacto(self):
        configuracion = ConfiguracionTienda.objects.get()
        configuracion.telefono_contacto = "llámanos"
        with self.assertRaises(ValidationError) as error:
            configuracion.full_clean()
        self.assertIn("telefono_contacto", error.exception.message_dict)


class CodigoPedidoTests(TestCase):
    def test_codigo_correlativo_por_anio(self):
        anio = timezone.localdate().year
        self.assertEqual(crear_pedido().codigo, f"BJ-{anio}-0001")
        self.assertEqual(crear_pedido().codigo, f"BJ-{anio}-0002")

    def test_cada_anio_empieza_desde_uno(self):
        self.assertEqual(CorrelativoPedido.siguiente_codigo(2025), "BJ-2025-0001")
        self.assertEqual(CorrelativoPedido.siguiente_codigo(2030), "BJ-2030-0001")
        self.assertEqual(CorrelativoPedido.siguiente_codigo(2025), "BJ-2025-0002")

    def test_guardar_de_nuevo_no_cambia_el_codigo(self):
        pedido = crear_pedido()
        codigo = pedido.codigo
        pedido.estado = EstadoPedido.CONFIRMADO
        pedido.save()
        self.assertEqual(pedido.codigo, codigo)

    def test_token_de_acceso_unico(self):
        self.assertNotEqual(crear_pedido().token_acceso, crear_pedido().token_acceso)


class CodigoPedidoConcurrenciaTests(TransactionTestCase):
    def test_pedidos_simultaneos_reciben_codigos_distintos(self):
        codigos, errores = [], []

        def crear():
            try:
                codigos.append(crear_pedido().codigo)
            except Exception as error:
                errores.append(error)
            finally:
                connection.close()

        hilos = [threading.Thread(target=crear) for _ in range(8)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join()

        self.assertEqual(errores, [])
        self.assertEqual(len(set(codigos)), 8)


class PedidoTests(TestCase):
    def assertRechaza(self, **campos):
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_pedido(**campos)

    def test_valores_iniciales(self):
        pedido = crear_pedido()
        self.assertEqual(pedido.estado, EstadoPedido.PENDIENTE)
        self.assertIsNone(pedido.usuario_id)

    def test_envio_exige_direccion_distrito_y_referencia(self):
        pedido = Pedido(
            nombre_completo="Ana Quispe",
            telefono="987654321",
            subtotal=Decimal("39.80"),
            **{**ENVIO, "direccion": "", "distrito": " ", "referencia": ""},
        )
        with self.assertRaises(ValidationError) as error:
            pedido.full_clean()
        self.assertTrue(
            {"direccion", "distrito", "referencia"} <= set(error.exception.message_dict)
        )

    def test_envio_completo_es_valido(self):
        pedido = crear_pedido(**ENVIO)
        pedido.full_clean()

    def test_telefono_peruano(self):
        for telefono in ("887654321", "98765432", "9876543210"):
            pedido = crear_pedido()
            pedido.telefono = telefono
            with self.assertRaises(ValidationError):
                pedido.full_clean()

    def test_la_base_rechaza_envio_sin_direccion(self):
        self.assertRechaza(**{**ENVIO, "direccion": ""})

    def test_la_base_rechaza_un_total_que_no_cuadra(self):
        self.assertRechaza(total=Decimal("10.00"))

    def test_recojo_no_tiene_costo_de_envio(self):
        self.assertRechaza(costo_envio=Decimal("20.00"), total=Decimal("59.80"))


class LineaPedidoTests(TestCase):
    def test_subtotal_debe_cuadrar(self):
        pedido = crear_pedido()
        linea = crear_linea(pedido)
        self.assertEqual(linea.subtotal, Decimal("39.80"))
        linea.subtotal = Decimal("1.00")
        with self.assertRaises(IntegrityError), transaction.atomic():
            linea.save()

    def test_una_linea_por_variante(self):
        pedido = crear_pedido()
        crear_linea(pedido, variante_id=5)
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_linea(pedido, variante_id=5)


class HistorialEstadoPedidoTests(TestCase):
    def setUp(self):
        self.cambio = HistorialEstadoPedido.objects.create(
            pedido=crear_pedido(), estado_nuevo=EstadoPedido.PENDIENTE
        )

    def test_no_se_puede_modificar(self):
        self.cambio.comentario = "otro"
        with self.assertRaises(ValidationError):
            self.cambio.save()

    def test_no_se_puede_eliminar(self):
        with self.assertRaises(ValidationError):
            self.cambio.delete()
