from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditoria import services as auditoria
from apps.inventario import services
from apps.inventario.excepciones import InventarioError
from apps.inventario.permisos import GestionaInventario
from apps.inventario.serializers import (
    ESTADOS_FILTRO,
    AjusteSerializer,
    DisponibilidadVarianteSerializer,
    EntradaSerializer,
    FiltrosMovimientosSerializer,
    FiltrosStockSerializer,
    IdsSerializer,
    MovimientoSerializer,
    StockAdminSerializer,
    StockSerializer,
)


class Paginacion(PageNumberPagination):
    page_query_param = "pagina"

    def get_paginated_response(self, data):
        return Response(
            {
                "count": self.page.paginator.count,
                "total_paginas": self.page.paginator.num_pages,
                "pagina": self.page.number,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )


def _validar(serializer_class, datos):
    serializer = serializer_class(data=datos)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def _error(error):
    return Response({"error": error.codigo, "detalle": str(error)}, status=error.estado_http)


class _Publica(APIView):
    # Sin autenticación: una cookie "access" caducada no debe bloquear la tienda.
    authentication_classes = ()
    permission_classes = (AllowAny,)
    http_method_names = ("get", "head", "options")


class _SoloAdmin(APIView):
    permission_classes = (GestionaInventario,)


class DisponibilidadVariantesView(_Publica):
    def get(self, request):
        ids = _validar(IdsSerializer, request.query_params)["ids"]
        disponibilidad = services.obtener_disponibilidad_variantes(ids)
        return Response(DisponibilidadVarianteSerializer(disponibilidad, many=True).data)


class DisponibilidadProductosView(_Publica):
    def get(self, request):
        ids = _validar(IdsSerializer, request.query_params)["ids"]
        con_stock = services.obtener_disponibilidad_productos(ids)
        return Response(
            [
                {"producto_id": producto_id, "agotado": not con_stock[producto_id]}
                for producto_id in ids
            ]
        )


class StockView(_SoloAdmin):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = _validar(FiltrosStockSerializer, request.query_params)
        stocks = services.filtrar_stock(ESTADOS_FILTRO.get(filtros.get("estado")))
        paginacion = Paginacion()
        pagina = paginacion.paginate_queryset(stocks, request, view=self)
        datos = StockAdminSerializer(services.detallar_stock(pagina), many=True).data
        return paginacion.get_paginated_response(datos)


class MovimientosView(_SoloAdmin):
    http_method_names = ("get", "head", "options")
    permisos_extra = ("inventario.view_movimientoinventario",)

    def get(self, request):
        filtros = _validar(FiltrosMovimientosSerializer, request.query_params)
        movimientos = services.filtrar_movimientos(
            variante_id=filtros.get("variante"),
            tipo=filtros.get("tipo"),
            desde=filtros.get("desde"),
            hasta=filtros.get("hasta"),
        )
        paginacion = Paginacion()
        pagina = paginacion.paginate_queryset(movimientos, request, view=self)
        return paginacion.get_paginated_response(MovimientoSerializer(pagina, many=True).data)


class EntradasView(_SoloAdmin):
    http_method_names = ("post", "options")

    def post(self, request):
        datos = _validar(EntradaSerializer, request.data)
        try:
            stock = services.registrar_entrada(
                datos["variante_id"],
                datos["cantidad"],
                datos["motivo"],
                request.user.pk,
                ip=auditoria.ip_de(request),
            )
        except InventarioError as error:
            return _error(error)
        return Response(StockSerializer(stock).data, status=status.HTTP_201_CREATED)


class AjustesView(_SoloAdmin):
    http_method_names = ("post", "options")

    def post(self, request):
        datos = _validar(AjusteSerializer, request.data)
        try:
            stock = services.ajustar_stock(
                datos["variante_id"],
                datos["nueva_cantidad"],
                datos["motivo"],
                request.user.pk,
                ip=auditoria.ip_de(request),
            )
        except InventarioError as error:
            return _error(error)
        return Response(StockSerializer(stock).data)
