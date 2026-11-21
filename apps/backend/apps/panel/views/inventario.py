from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from apps.auditoria import services as auditoria
from apps.inventario import services as inventario
from apps.inventario import views as inventario_views
from apps.inventario.serializers import ESTADOS_FILTRO
from apps.panel.serializers import (
    FiltrosMovimientosPanelSerializer,
    FiltrosStockPanelSerializer,
    MovimientoPanelSerializer,
    ResumenInventarioSerializer,
    StockPanelSerializer,
    UmbralSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad

LEER = (TieneCapacidad(usuarios.INVENTARIO_VER),)
EDITAR = (TieneCapacidad(usuarios.INVENTARIO_GESTIONAR),)


class _ConPermisoPorMetodo:
    # Leer basta con inventario.ver; entradas, ajustes y mínimos exigen inventario.gestionar.
    def get_permissions(self):
        return list(LEER if self.request.method in SAFE_METHODS else EDITAR)


class _Inventario(_ConPermisoPorMetodo, VistaPanel):
    pass


class StockView(_Inventario):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosStockPanelSerializer, request.query_params)
        stocks = inventario.filtrar_stock_panel(
            ESTADOS_FILTRO.get(filtros.get("estado")),
            filtros.get("q", ""),
            variante_id=filtros.get("variante"),
        )
        return paginar(self, stocks, inventario.detallar_stock_panel, StockPanelSerializer)


class ResumenView(_Inventario):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        return Response(ResumenInventarioSerializer(inventario.resumir_inventario()).data)


class UmbralView(_Inventario):
    http_method_names = ("patch", "options")

    def patch(self, request, variante_id):
        datos = validar(UmbralSerializer, request.data)
        stock = inventario.cambiar_umbral(
            variante_id, datos["umbral_stock_bajo"], request.user.pk, ip=auditoria.ip_de(request)
        )
        return Response(StockPanelSerializer(stock).data)


def _con_autor(movimientos):
    datos = inventario.detallar_movimientos(movimientos)
    emails = usuarios.obtener_emails_por_ids({m.usuario_id for m in datos if m.usuario_id})
    return [{**vars(m), "usuario": emails.get(m.usuario_id)} for m in datos]


class MovimientosView(_Inventario):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosMovimientosPanelSerializer, request.query_params)
        movimientos = inventario.filtrar_movimientos(
            variante_id=filtros.get("variante"),
            tipo=filtros.get("tipo"),
            busqueda=filtros.get("q", ""),
        )
        return paginar(self, movimientos, _con_autor, MovimientoPanelSerializer)


# Los endpoints que ya existían en /api/inventario/, con el permiso del panel.


class EntradasView(_ConPermisoPorMetodo, inventario_views.EntradasView):
    pass


class AjustesView(_ConPermisoPorMetodo, inventario_views.AjustesView):
    pass
