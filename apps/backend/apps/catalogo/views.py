from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.utils.urls import remove_query_param, replace_query_param
from rest_framework.views import APIView

from apps.catalogo import services
from apps.catalogo.serializers import (
    CategoriaArbolSerializer,
    CategoriaSerializer,
    FiltrosCategoriasSerializer,
    FiltrosProductosSerializer,
    ProductoDetalleSerializer,
    ProductoResumenSerializer,
    TamanoSerializer,
)

PRODUCTO_NO_ENCONTRADO = {
    "error": "producto_no_encontrado",
    "detalle": "El producto no existe o no está disponible.",
}


class _Publica(APIView):
    # Sin autenticación: una cookie "access" caducada no debe bloquear el catálogo.
    authentication_classes = ()
    permission_classes = (AllowAny,)
    http_method_names = ("get", "head", "options")


def _validar(serializer_class, request):
    serializer = serializer_class(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def _url_pagina(request, pagina, total_paginas):
    if pagina < 1 or pagina > total_paginas:
        return None
    url = request.build_absolute_uri()
    if pagina == 1:
        return remove_query_param(url, "pagina")
    return replace_query_param(url, "pagina", pagina)


class CategoriasView(_Publica):
    def get(self, request):
        filtros = _validar(FiltrosCategoriasSerializer, request)
        if filtros["destacadas"]:
            destacadas = services.obtener_categorias(solo_destacadas=True)
            return Response(CategoriaSerializer(destacadas, many=True).data)
        arbol = services.obtener_arbol_categorias()
        return Response(CategoriaArbolSerializer(arbol, many=True).data)


class TamanosView(_Publica):
    def get(self, request):
        tamanos = services.obtener_tamanos_disponibles()
        return Response(TamanoSerializer(tamanos, many=True).data)


class ProductosView(_Publica):
    def get(self, request):
        datos = _validar(FiltrosProductosSerializer, request)
        filtros = services.FiltrosProductos(
            categoria=datos.get("categoria"),
            tamano=datos.get("tamano"),
            precio_min=datos.get("precio_min"),
            precio_max=datos.get("precio_max"),
            busqueda=datos["q"].strip(),
            con_descuento=datos["con_descuento"],
            orden=datos["orden"],
        )
        try:
            pagina = services.listar_productos(filtros, pagina=datos["pagina"])
        except services.PaginaInvalida as error:
            return Response(
                {"error": "pagina_invalida", "detalle": str(error)},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {
                "count": pagina.total,
                "total_paginas": pagina.total_paginas,
                "pagina": pagina.pagina,
                "next": _url_pagina(request, pagina.pagina + 1, pagina.total_paginas),
                "previous": _url_pagina(request, pagina.pagina - 1, pagina.total_paginas),
                "results": ProductoResumenSerializer(pagina.productos, many=True).data,
            }
        )


class ProductosDestacadosView(_Publica):
    def get(self, request):
        productos = services.obtener_productos_destacados()
        return Response(ProductoResumenSerializer(productos, many=True).data)


class ProductoDetalleView(_Publica):
    def get(self, request, slug):
        producto = services.obtener_producto_por_slug(slug)
        if producto is None:
            return Response(PRODUCTO_NO_ENCONTRADO, status=status.HTTP_404_NOT_FOUND)
        return Response(ProductoDetalleSerializer(producto).data)


class ProductosRelacionadosView(_Publica):
    def get(self, request, slug):
        producto = services.obtener_producto_por_slug(slug)
        if producto is None:
            return Response(PRODUCTO_NO_ENCONTRADO, status=status.HTTP_404_NOT_FOUND)
        relacionados = services.obtener_productos_relacionados(producto)
        return Response(ProductoResumenSerializer(relacionados, many=True).data)
