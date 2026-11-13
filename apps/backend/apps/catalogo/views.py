from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalogo import services
from apps.catalogo.serializers import CategoriaSerializer, ProductoResumenSerializer


class _Publica(APIView):
    # Sin autenticación: una cookie "access" caducada no debe bloquear el catálogo.
    authentication_classes = ()
    permission_classes = (AllowAny,)


class CategoriasDestacadasView(_Publica):
    def get(self, request):
        categorias = services.obtener_categorias_destacadas()
        return Response(
            CategoriaSerializer(categorias, many=True, context={"request": request}).data
        )


class ProductosDestacadosView(_Publica):
    def get(self, request):
        productos = services.obtener_productos_destacados()
        return Response(
            ProductoResumenSerializer(productos, many=True, context={"request": request}).data
        )
