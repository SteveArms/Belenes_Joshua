from django.test import TestCase

from apps.auditoria.models import RegistroAuditoria
from apps.catalogo.tests.fabricas import crear_producto
from apps.inventario import services as inventario
from apps.panel.tests.utilidades import cliente_api, crear_personal

INVENTARIO = "/api/panel/inventario/"


class _BaseInventarioDelPanelTests(TestCase):
    def setUp(self):
        producto = crear_producto(
            nombre="Pesebre andino",
            variantes=[
                {"nombre": "Nro 0", "precio": "50.00"},
                {"nombre": "Nro 1", "precio": "80.00"},
                {"nombre": "Nro 2", "precio": "120.00"},
            ],
        )
        self.agotada, self.baja, self.ok = producto.variantes.order_by("orden", "id")
        inventario.ajustar_stock(self.baja.pk, 2, "Carga")
        inventario.ajustar_stock(self.ok.pk, 20, "Carga")
        self.personal = crear_personal("inventario")
        self.api = cliente_api(self.personal)


class InventarioDelPanelTests(_BaseInventarioDelPanelTests):
    def test_listado_incluye_variantes_sin_stock_registrado(self):
        cuerpo = self.api.get(INVENTARIO).json()
        filas = {fila["variante_id"]: fila for fila in cuerpo["results"]}
        self.assertEqual(cuerpo["count"], 3)
        agotada = filas[self.agotada.pk]
        self.assertEqual(agotada["producto"], "Pesebre andino")
        self.assertEqual(agotada["tamano"], "Nro 0")
        self.assertEqual((agotada["disponible"], agotada["estado"]), (0, "agotado"))
        for campo in ("imagen_url", "reservado", "vendible", "umbral_stock_bajo", "sku"):
            self.assertIn(campo, agotada)
        self.assertEqual(filas[self.baja.pk]["estado"], "stock_bajo")

    def test_filtros_por_estado_y_busqueda(self):
        cuerpo = self.api.get(INVENTARIO, {"estado": "bajo"}).json()
        self.assertEqual([f["variante_id"] for f in cuerpo["results"]], [self.baja.pk])
        self.assertEqual(self.api.get(INVENTARIO, {"q": "andino"}).json()["count"], 3)
        self.assertEqual(self.api.get(INVENTARIO, {"q": "árbol"}).json()["count"], 0)

    def test_resumen(self):
        resumen = self.api.get(f"{INVENTARIO}resumen/").json()
        self.assertEqual(resumen, {"total_variantes": 3, "agotados": 1, "stock_bajo": 1})

    def test_editar_el_minimo_queda_en_auditoria(self):
        respuesta = self.api.patch(
            f"{INVENTARIO}{self.ok.pk}/umbral/", {"umbral_stock_bajo": 25}, format="json"
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["umbral_stock_bajo"], 25)
        self.assertEqual(respuesta.json()["estado"], "stock_bajo")
        registro = RegistroAuditoria.objects.get(modulo="inventario")
        self.assertEqual(registro.datos_antes, {"umbral_stock_bajo": 3})
        self.assertEqual(registro.datos_despues, {"umbral_stock_bajo": 25})
        self.assertEqual(registro.usuario_id, self.personal.pk)

    def test_minimo_invalido(self):
        url = f"{INVENTARIO}{self.ok.pk}/umbral/"
        self.assertEqual(
            self.api.patch(url, {"umbral_stock_bajo": -1}, format="json").status_code, 400
        )
        respuesta = self.api.patch(
            f"{INVENTARIO}999999/umbral/", {"umbral_stock_bajo": 2}, format="json"
        )
        self.assertEqual(respuesta.status_code, 404)

    def test_entradas_y_ajustes_desde_el_panel_se_auditan(self):
        respuesta = self.api.post(
            f"{INVENTARIO}entradas/",
            {"variante_id": self.baja.pk, "cantidad": 5, "motivo": "Llegó mercadería"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json()["disponible"], 7)
        self.api.post(
            f"{INVENTARIO}ajustes/",
            {"variante_id": self.ok.pk, "nueva_cantidad": 18, "motivo": "Conteo"},
            format="json",
        )
        registros = RegistroAuditoria.objects.filter(modulo="inventario").order_by("pk")
        self.assertEqual(
            [(r.datos_antes, r.datos_despues) for r in registros],
            [({"disponible": 2}, {"disponible": 7}), ({"disponible": 20}, {"disponible": 18})],
        )
        movimientos = self.api.get(f"{INVENTARIO}movimientos/", {"variante": self.baja.pk})
        self.assertEqual(movimientos.status_code, 200)

    def test_las_rutas_antiguas_siguen_funcionando(self):
        respuesta = self.api.get("/api/inventario/stock/")
        self.assertEqual(respuesta.status_code, 200)
        respuesta = self.api.post(
            "/api/inventario/entradas/",
            {"variante_id": self.ok.pk, "cantidad": 1, "motivo": "Prueba"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 201)


class MovimientosYVarianteTests(_BaseInventarioDelPanelTests):
    def test_filtro_por_variante(self):
        cuerpo = self.api.get(INVENTARIO, {"variante": self.baja.pk}).json()
        self.assertEqual([f["variante_id"] for f in cuerpo["results"]], [self.baja.pk])

    def test_movimientos_con_producto_tamano_y_autor(self):
        self.api.post(
            f"{INVENTARIO}entradas/",
            {"variante_id": self.baja.pk, "cantidad": 5, "motivo": "Producción de taller"},
            format="json",
        )
        cuerpo = self.api.get(f"{INVENTARIO}movimientos/", {"q": "andino"}).json()
        entrada = cuerpo["results"][0]
        self.assertEqual(entrada["producto"], "Pesebre andino")
        self.assertEqual(entrada["tamano"], "Nro 1")
        self.assertEqual(entrada["tipo_nombre"], "Entrada")
        self.assertEqual(entrada["usuario"], self.personal.email)
        self.assertEqual(entrada["stock_resultante"], 7)
        sin_resultados = self.api.get(f"{INVENTARIO}movimientos/", {"q": "palmera"}).json()
        self.assertEqual(sin_resultados["count"], 0)

    def test_catalogo_ve_el_stock_sin_modificarlo(self):
        api = cliente_api(crear_personal("catalogo"))
        self.assertEqual(api.get(INVENTARIO).status_code, 200)
        respuesta = api.post(
            f"{INVENTARIO}entradas/",
            {"variante_id": self.baja.pk, "cantidad": 1, "motivo": "x"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 403)
