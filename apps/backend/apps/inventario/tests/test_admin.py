from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.catalogo.tests.fabricas import crear_categoria, crear_producto
from apps.inventario.models import MovimientoInventario, ReservaStock, Stock, TipoMovimiento

LISTADO = "/admin/inventario/stock/"


def crear_casa(nombre="Casa colonial"):
    return crear_producto(
        crear_categoria(nombre=f"Categoría {nombre}"),
        nombre=nombre,
        variantes=[{"nombre": "Nro 0"}, {"nombre": "Nro 1"}],
    )


class AdminInventarioTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            email="admin@ejemplo.com", password="clave-segura-1"
        )
        self.client.force_login(admin)
        casa = crear_casa()
        self.nro_0, self.nro_1 = casa.variantes.order_by("orden")
        molino = crear_casa("Molino de piedra").variantes.get(nombre="Nro 0")
        self.ok = Stock.objects.create(variante_id=self.nro_0.pk, cantidad_disponible=20)
        self.bajo = Stock.objects.create(
            variante_id=self.nro_1.pk, cantidad_disponible=5, cantidad_reservada=3
        )
        self.agotado = Stock.objects.create(variante_id=molino.pk, cantidad_disponible=0)

    def filas(self, query=""):
        respuesta = self.client.get(f"{LISTADO}?{query}")
        self.assertEqual(respuesta.status_code, 200)
        return [stock.variante_id for stock in respuesta.context["cl"].result_list]

    def test_listado_con_datos_del_catalogo_y_estado(self):
        respuesta = self.client.get(LISTADO)

        for texto in (
            "Casa colonial",
            "Nro 1",
            "CASA-COLONIAL-NRO-1",
            "Molino de piedra",
            "Agotado",
            "Stock bajo",
            "OK",
        ):
            self.assertContains(respuesta, texto)
        self.assertContains(respuesta, '<td class="field-vendible">2</td>', html=True)

    def test_variante_inexistente_no_rompe_el_listado(self):
        Stock.objects.create(variante_id=999_999)
        self.assertContains(self.client.get(LISTADO), "Variante 999999 no encontrada")

    def test_filtro_por_estado(self):
        self.assertEqual(self.filas("estado=agotado"), [self.agotado.variante_id])
        self.assertEqual(self.filas("estado=stock_bajo"), [self.bajo.variante_id])
        self.assertEqual(self.filas("estado=ok"), [self.ok.variante_id])

    def test_busqueda_por_sku_nombre_o_id(self):
        self.assertEqual(self.filas("q=casa-colonial-nro-1"), [self.nro_1.pk])
        self.assertCountEqual(self.filas("q=colonial"), [self.nro_0.pk, self.nro_1.pk])
        self.assertEqual(self.filas(f"q={self.agotado.variante_id}"), [self.agotado.variante_id])
        self.assertEqual(self.filas("q=inexistente"), [])

    def test_consultas_no_crecen_con_las_filas(self):
        def consultas():
            with CaptureQueriesContext(connection) as capturadas:
                self.client.get(LISTADO)
            return len(capturadas)

        antes = consultas()
        for numero in range(5):
            variante = crear_casa(f"Casa {numero}").variantes.first()
            Stock.objects.create(variante_id=variante.pk, cantidad_disponible=numero)
        self.assertEqual(consultas(), antes)

    def test_alta_valida_que_la_variante_exista(self):
        respuesta = self.client.post(
            f"{LISTADO}add/", {"variante_id": "999999", "umbral_stock_bajo": "3"}
        )
        self.assertContains(respuesta, "No existe una variante con ese id")

        nueva = crear_casa("Pozo").variantes.first()
        respuesta = self.client.post(
            f"{LISTADO}add/", {"variante_id": nueva.pk, "umbral_stock_bajo": "5"}
        )
        self.assertEqual(respuesta.status_code, 302)
        stock = Stock.objects.get(variante_id=nueva.pk)
        self.assertEqual((stock.cantidad_disponible, stock.umbral_stock_bajo), (0, 5))

    def test_las_cantidades_no_se_editan_a_mano(self):
        respuesta = self.client.get(f"{LISTADO}{self.ok.pk}/change/")
        self.assertContains(respuesta, "Casa colonial")
        self.assertNotIn("cantidad_disponible", respuesta.context["adminform"].form.fields)

    def test_accion_lleva_al_formulario_con_un_solo_stock(self):
        datos = {"action": "registrar_movimiento", "_selected_action": [self.ok.pk]}
        respuesta = self.client.post(LISTADO, datos)
        self.assertRedirects(respuesta, f"{LISTADO}{self.ok.pk}/movimiento/")

        datos["_selected_action"] = [self.ok.pk, self.bajo.pk]
        respuesta = self.client.post(LISTADO, datos, follow=True)
        self.assertContains(respuesta, "Selecciona un solo stock")

    def test_formulario_de_movimiento_valida_los_datos(self):
        url = f"{LISTADO}{self.bajo.pk}/movimiento/"
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "Casa colonial")
        self.assertContains(respuesta, "Vendible: 2")

        respuesta = self.client.post(url, {"tipo": "entrada", "cantidad": "0", "motivo": " "})
        self.assertContains(respuesta, "Escribe el motivo del movimiento.")
        self.assertContains(respuesta, "Una entrada debe sumar al menos 1 unidad.")
        respuesta = self.client.post(url, {"tipo": "venta", "cantidad": "1", "motivo": "x"})
        self.assertEqual(respuesta.status_code, 200)
        respuesta = self.client.post(url, {"tipo": "ajuste", "cantidad": "2", "motivo": "Conteo"})
        self.assertContains(respuesta, "no puede ser menor que lo reservado (3)")
        self.assertFalse(MovimientoInventario.objects.exists())

    def test_entrada_y_ajuste_desde_el_admin_registran_el_movimiento(self):
        url = f"{LISTADO}{self.bajo.pk}/movimiento/"

        respuesta = self.client.post(
            url, {"tipo": "entrada", "cantidad": "4", "motivo": "Compra al taller"}, follow=True
        )
        self.assertContains(respuesta, "Movimiento registrado. Disponible: 9, vendible: 6.")
        self.client.post(url, {"tipo": "ajuste", "cantidad": "7", "motivo": "Conteo físico"})

        self.bajo.refresh_from_db()
        self.assertEqual(self.bajo.cantidad_disponible, 7)
        movimientos = MovimientoInventario.objects.order_by("id")
        self.assertEqual(
            list(movimientos.values_list("tipo", "cantidad", "motivo")),
            [
                (TipoMovimiento.ENTRADA, 4, "Compra al taller"),
                (TipoMovimiento.AJUSTE_NEGATIVO, 2, "Conteo físico"),
            ],
        )
        self.assertEqual(movimientos.first().usuario_id, respuesta.context["user"].pk)

    def test_movimientos_y_reservas_son_de_solo_lectura(self):
        movimiento = MovimientoInventario.objects.create(
            variante_id=self.nro_0.pk,
            tipo=TipoMovimiento.ENTRADA,
            cantidad=20,
            stock_resultante=20,
            motivo="Inventario inicial",
        )
        reserva = ReservaStock.objects.create(
            variante_id=self.nro_0.pk,
            cantidad=1,
            referencia="checkout-1",
            expira_en=timezone.now() + timedelta(minutes=15),
        )
        for base, obj, filtro in (
            ("/admin/inventario/movimientoinventario/", movimiento, "tipo__exact=entrada"),
            ("/admin/inventario/reservastock/", reserva, "estado__exact=activa"),
        ):
            with self.subTest(base=base):
                self.assertEqual(self.client.get(base).status_code, 200)
                self.assertEqual(self.client.get(f"{base}?{filtro}").status_code, 200)
                self.assertEqual(self.client.get(f"{base}add/").status_code, 403)
                self.assertEqual(self.client.post(f"{base}{obj.pk}/delete/").status_code, 403)
                self.assertNotContains(
                    self.client.get(f"{base}{obj.pk}/change/"), 'type="submit" value="Guardar"'
                )
