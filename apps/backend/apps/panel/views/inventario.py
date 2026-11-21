from rest_framework.response import Response

from apps.auditoria import services as auditoria
from apps.inventario import services as inventario
from apps.inventario import views as inventario_views
from apps.inventario.serializers import ESTADOS_FILTRO
from apps.panel.serializers import (
    FiltrosStockPanelSerializer,
    ResumenInventarioSerializer,
    StockPanelSerializer,
    UmbralSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad

PERMISO = (TieneCapacidad(usuarios.INVENTARIO_GESTIONAR),)


class _Inventario(VistaPanel):
    permission_classes = PERMISO


class StockView(_Inventario):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosStockPanelSerializer, request.query_params)
        stocks = inventario.filtrar_stock_panel(
            ESTADOS_FILTRO.get(filtros.get("estado")), filtros.get("q", "")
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


# Los endpoints que ya existían en /api/inventario/, con el permiso del panel.


class MovimientosView(inventario_views.MovimientosView):
    permission_classes = PERMISO


class EntradasView(inventario_views.EntradasView):
    permission_classes = PERMISO


class AjustesView(inventario_views.AjustesView):
    permission_classes = PERMISO
