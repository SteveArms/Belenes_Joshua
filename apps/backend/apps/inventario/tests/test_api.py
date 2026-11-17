from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.tests.fabricas import crear_categoria, crear_producto
from apps.inventario import services
from apps.inventario.models import MovimientoInventario, Stock, TipoMovimiento
from apps.usuarios.services import asignar_rol

API = "/api/inventario"
Usuario = get_user_model()


class BaseApi(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.casa = crear_producto(
            crear_categoria(nombre="Casas para villa"),
            nombre="Casa colonial",
            variantes=[{"nombre": "Nro 0"}, {"nombre": "Nro 1"}, {"nombre": "Nro 2"}],
        )
        self.v0, self.v1, self.v2 = self.casa.variantes.order_by("orden").values_list(
            "pk", flat=True
        )

    def con_stock(self, variante_id, disponible, reservada=0, umbral=3):
        Stock.objects.create(
            variante_id=variante_id,
            cantidad_disponible=disponible,
            cantidad_reservada=reservada,
            umbral_stock_bajo=umbral,
        )


class DisponibilidadVariantesTests(BaseApi):
    URL = f"{API}/disponibilidad/variantes/"

    def test_formato_estados_y_tope_de_diez(self):
        self.con_stock(self.v0, 50)
        self.con_stock(self.v1, 5, reservada=2)

        respuesta = self.client.get(f"{self.URL}?ids={self.v0},{self.v1},{self.v2},999999")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            [
                {"variante_id": self.v0, "estado": "disponible", "cantidad_maxima": 10},
                {"variante_id": self.v1, "estado": "pocas_unidades", "cantidad_maxima": 3},
                {"variante_id": self.v2, "estado": "agotado", "cantidad_maxima": 0},
                {"variante_id": 999999, "estado": "agotado", "cantidad_maxima": 0},
            ],
        )

    def test_cantidad_maxima_es_lo_vendible_por_debajo_del_tope(self):
        for vendible, esperado in ((9, 9), (10, 10), (11, 10), (1, 1)):
            Stock.objects.all().delete()
            self.con_stock(self.v0, vendible, umbral=0)
            with self.subTest(vendible=vendible):
                datos = self.client.get(f"{self.URL}?ids={self.v0}").json()
                self.assertEqual(datos[0]["cantidad_maxima"], esperado)

    def test_ids_repetidos_y_espacios(self):
        respuesta = self.client.get(f"{self.URL}?ids= {self.v0}, {self.v0},")
        self.assertEqual([d["variante_id"] for d in respuesta.json()], [self.v0])


class DisponibilidadProductosTests(BaseApi):
    URL = f"{API}/disponibilidad/productos/"

    def test_agotado_solo_si_ninguna_variante_tiene_stock(self):
        sin_stock = crear_producto(nombre="Pozo", variantes=[{"nombre": "Nro 0"}])
        self.con_stock(self.v2, 1)

        respuesta = self.client.get(f"{self.URL}?ids={self.casa.pk},{sin_stock.pk}")

        self.assertEqual(
            respuesta.json(),
            [
                {"producto_id": self.casa.pk, "agotado": False},
                {"producto_id": sin_stock.pk, "agotado": True},
            ],
        )


class ValidacionIdsTests(BaseApi):
    def test_ids_invalidos(self):
        for url in (f"{API}/disponibilidad/variantes/", f"{API}/disponibilidad/productos/"):
            for query in ("", "?ids=", "?ids=abc", "?ids=1,dos", "?ids=-1", "?ids=1.5"):
                with self.subTest(url=url, query=query):
                    respuesta = self.client.get(f"{url}{query}")
                    self.assertEqual(respuesta.status_code, 400)
                    self.assertEqual(respuesta.json()["error"], "datos_invalidos")
                    self.assertIn("ids", respuesta.json()["campos"])

    def test_como_maximo_cincuenta_ids(self):
        url = f"{API}/disponibilidad/variantes/"
        self.assertEqual(
            self.client.get(f"{url}?ids={','.join(map(str, range(1, 51)))}").status_code, 200
        )
        respuesta = self.client.get(f"{url}?ids={','.join(map(str, range(1, 52)))}")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("50", respuesta.json()["campos"]["ids"][0])

    def test_publicos_solo_get_y_sin_sesion(self):
        self.client.cookies["access"] = "token-invalido"
        url = f"{API}/disponibilidad/variantes/"
        self.assertEqual(self.client.get(f"{url}?ids=1").status_code, 200)
        respuesta = self.client.post(url, {"ids": "1"})
        self.assertEqual(respuesta.status_code, 405)
        self.assertEqual(respuesta.json()["error"], "metodo_no_permitido")


class PermisosAdminTests(BaseApi):
    PRIVADAS = (
        ("get", f"{API}/stock/"),
        ("get", f"{API}/movimientos/"),
        ("post", f"{API}/entradas/"),
        ("post", f"{API}/ajustes/"),
    )

    def test_anonimo_y_usuario_normal_no_acceden(self):
        cliente = Usuario.objects.create_user(email="cliente@ejemplo.com", password="Clave-123!")
        for usuario, estado, codigo in (
            (None, 401, "no_autenticado"),
            (cliente, 403, "permiso_denegado"),
        ):
            self.client.force_authenticate(usuario)
            for metodo, url in self.PRIVADAS:
                with self.subTest(usuario=usuario, url=url, metodo=metodo):
                    respuesta = getattr(self.client, metodo)(url, {}, format="json")
                    self.assertEqual(respuesta.status_code, estado)
                    self.assertEqual(respuesta.json()["error"], codigo)
        self.assertFalse(MovimientoInventario.objects.exists())


class BaseAdminApi(BaseApi):
    def setUp(self):
        super().setUp()
        self.admin = Usuario.objects.create_user(email="admin@ejemplo.com", password="Clave-123!")
        asignar_rol(self.admin.email, "inventario")
        self.client.force_authenticate(self.admin)


class StockAdminApiTests(BaseAdminApi):
    URL = f"{API}/stock/"

    def setUp(self):
        super().setUp()
        self.con_stock(self.v0, 20)
        self.con_stock(self.v1, 5, reservada=3)
        self.con_stock(self.v2, 0)

    def test_formato_con_datos_del_catalogo(self):
        datos = self.client.get(self.URL).json()

        self.assertEqual((datos["count"], datos["total_paginas"], datos["pagina"]), (3, 1, 1))
        primero = datos["results"][0]
        self.assertEqual(
            {clave: primero[clave] for clave in primero if clave != "fecha_actualizacion"},
            {
                "variante_id": self.v0,
                "producto": "Casa colonial",
                "variante": "Nro 0",
                "sku": "CASA-COLONIAL-NRO-0",
                "disponible": 20,
                "reservada": 0,
                "vendible": 20,
                "umbral_stock_bajo": 3,
                "estado": "ok",
            },
        )

    def test_filtros_por_estado(self):
        def ids(estado):
            resultados = self.client.get(f"{self.URL}?estado={estado}").json()["results"]
            return [fila["variante_id"] for fila in resultados]

        self.assertEqual(ids("agotado"), [self.v2])
        self.assertEqual(ids("bajo"), [self.v1])
        self.assertEqual(ids("ok"), [self.v0])
        respuesta = self.client.get(f"{self.URL}?estado=raro")
        self.assertEqual(
            (respuesta.status_code, respuesta.json()["error"]), (400, "datos_invalidos")
        )


class MovimientosAdminApiTests(BaseAdminApi):
    URL = f"{API}/movimientos/"

    def setUp(self):
        super().setUp()
        services.registrar_entrada(self.v0, 10, "Compra")
        services.registrar_entrada(self.v1, 4, "Compra")
        services.descontar_stock([(self.v0, 2)], referencia="P-1")

    def test_mas_recientes_primero_con_su_formato(self):
        datos = self.client.get(self.URL).json()

        self.assertEqual(datos["count"], 3)
        venta = datos["results"][0]
        self.assertEqual(
            {
                clave: venta[clave]
                for clave in ("variante_id", "tipo", "cantidad", "stock_resultante", "referencia")
            },
            {
                "variante_id": self.v0,
                "tipo": "venta",
                "cantidad": 2,
                "stock_resultante": 8,
                "referencia": "P-1",
            },
        )

    def test_filtros_por_variante_tipo_y_fecha(self):
        hoy = timezone.localdate()

        def contar(query):
            return self.client.get(f"{self.URL}?{query}").json()["count"]

        self.assertEqual(contar(f"variante={self.v0}"), 2)
        self.assertEqual(contar(f"variante={self.v0}&tipo=entrada"), 1)
        self.assertEqual(contar(f"desde={hoy}&hasta={hoy}"), 3)
        self.assertEqual(contar(f"desde={hoy + timedelta(days=1)}"), 0)
        for query in ("variante=abc", "desde=ayer", f"desde={hoy}&hasta={hoy - timedelta(days=1)}"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(f"{self.URL}?{query}").status_code, 400)

    def test_paginado_de_veinte(self):
        for numero in range(20):
            services.registrar_entrada(self.v2, 1, f"Entrada {numero}")

        primera = self.client.get(self.URL).json()
        segunda = self.client.get(primera["next"]).json()

        self.assertEqual((primera["count"], primera["total_paginas"]), (23, 2))
        self.assertEqual((len(primera["results"]), len(segunda["results"])), (20, 3))
        self.assertIn("pagina=2", primera["next"])
        respuesta = self.client.get(f"{self.URL}?pagina=9")
        self.assertEqual((respuesta.status_code, respuesta.json()["error"]), (404, "no_encontrado"))


class EntradasYAjustesApiTests(BaseAdminApi):
    def test_entrada_registra_el_movimiento_con_el_usuario(self):
        respuesta = self.client.post(
            f"{API}/entradas/",
            {"variante_id": self.v0, "cantidad": 6, "motivo": "Compra al taller"},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(
            respuesta.json(),
            {"variante_id": self.v0, "disponible": 6, "reservada": 0, "vendible": 6},
        )
        movimiento = MovimientoInventario.objects.get()
        self.assertEqual(
            (movimiento.tipo, movimiento.usuario_id, movimiento.motivo),
            (TipoMovimiento.ENTRADA, self.admin.pk, "Compra al taller"),
        )

    def test_ajuste_fija_la_nueva_cantidad(self):
        self.con_stock(self.v0, 10)
        respuesta = self.client.post(
            f"{API}/ajustes/",
            {"variante_id": self.v0, "nueva_cantidad": 7, "motivo": "Conteo físico"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["disponible"], 7)
        self.assertEqual(MovimientoInventario.objects.get().tipo, TipoMovimiento.AJUSTE_NEGATIVO)

    def test_motivo_obligatorio_y_cantidades_validas(self):
        casos = (
            ("entradas", {"variante_id": self.v0, "cantidad": 1, "motivo": "  "}, "motivo"),
            ("entradas", {"variante_id": self.v0, "cantidad": 1}, "motivo"),
            ("entradas", {"variante_id": self.v0, "cantidad": 0, "motivo": "x"}, "cantidad"),
            (
                "ajustes",
                {"variante_id": self.v0, "nueva_cantidad": -1, "motivo": "x"},
                "nueva_cantidad",
            ),
        )
        for ruta, datos, campo in casos:
            with self.subTest(ruta=ruta, datos=datos):
                respuesta = self.client.post(f"{API}/{ruta}/", datos, format="json")
                self.assertEqual(respuesta.status_code, 400)
                self.assertEqual(respuesta.json()["error"], "datos_invalidos")
                self.assertIn(campo, respuesta.json()["campos"])
        motivo = self.client.post(
            f"{API}/entradas/", {"variante_id": self.v0, "cantidad": 1, "motivo": ""}, format="json"
        )
        self.assertEqual(motivo.json()["campos"]["motivo"], ["Escribe el motivo del movimiento."])
        self.assertFalse(MovimientoInventario.objects.exists())

    def test_errores_del_servicio_con_el_formato_de_la_api(self):
        self.con_stock(self.v0, 10, reservada=4)
        casos = (
            (
                "entradas",
                {"variante_id": 999999, "cantidad": 1, "motivo": "Compra"},
                404,
                "variante_no_existe",
            ),
            (
                "ajustes",
                {"variante_id": self.v0, "nueva_cantidad": 3, "motivo": "Conteo"},
                400,
                "cantidad_invalida",
            ),
        )
        for ruta, datos, estado, codigo in casos:
            with self.subTest(ruta=ruta):
                respuesta = self.client.post(f"{API}/{ruta}/", datos, format="json")
                self.assertEqual(respuesta.status_code, estado)
                self.assertEqual(respuesta.json()["error"], codigo)
                self.assertTrue(respuesta.json()["detalle"])
