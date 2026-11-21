from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from apps.auditoria import services as auditoria
from apps.catalogo import services as catalogo
from apps.panel.serializers_catalogo import (
    CategoriaEntradaSerializer,
    CategoriaPanelSerializer,
    CrearProductoSerializer,
    EditarImagenSerializer,
    FiltrosProductosPanelSerializer,
    OrdenSerializer,
    ProductoEntradaSerializer,
    ProductoPanelDetalleSerializer,
    ProductoPanelResumenSerializer,
    ResumenCatalogoSerializer,
    SubirImagenSerializer,
    VarianteEntradaSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad


def _autor(request):
    return {"usuario_id": request.user.pk, "ip": auditoria.ip_de(request)}


def _producto(detalle, estado=status.HTTP_200_OK):
    return Response(ProductoPanelDetalleSerializer(detalle).data, status=estado)


LEER = (TieneCapacidad(usuarios.CATALOGO_VER),)
EDITAR = (TieneCapacidad(usuarios.CATALOGO_GESTIONAR),)


class _Catalogo(VistaPanel):
    def get_permissions(self):
        # Leer basta con catalogo.ver; cualquier cambio exige catalogo.gestionar.
        return list(LEER if self.request.method in SAFE_METHODS else EDITAR)


# Categorías


class CategoriasView(_Catalogo):
    http_method_names = ("get", "post", "head", "options")

    def get(self, request):
        categorias = catalogo.listar_categorias_panel()
        return Response(CategoriaPanelSerializer(categorias, many=True).data)

    def post(self, request):
        datos = validar(CategoriaEntradaSerializer, request.data)
        categoria = catalogo.crear_categoria(datos, **_autor(request))
        return Response(CategoriaPanelSerializer(categoria).data, status=status.HTTP_201_CREATED)


class CategoriaView(_Catalogo):
    http_method_names = ("get", "patch", "head", "options")

    def get(self, request, categoria_id):
        return Response(
            CategoriaPanelSerializer(catalogo.obtener_categoria_panel(categoria_id)).data
        )

    def patch(self, request, categoria_id):
        datos = validar(CategoriaEntradaSerializer, request.data, parcial=True)
        categoria = catalogo.editar_categoria(categoria_id, datos, **_autor(request))
        return Response(CategoriaPanelSerializer(categoria).data)


# Productos


class ResumenProductosView(_Catalogo):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        return Response(ResumenCatalogoSerializer(catalogo.resumir_catalogo()).data)


class ProductosView(_Catalogo):
    http_method_names = ("get", "post", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosProductosPanelSerializer, request.query_params)
        productos = catalogo.filtrar_productos_panel(
            busqueda=filtros.get("q", ""),
            categoria_id=filtros.get("categoria"),
            activo=filtros.get("activo"),
            destacado=filtros.get("destacado"),
            sin_stock=filtros.get("sin_stock"),
            orden=filtros.get("orden", "recientes"),
        )
        return paginar(
            self, productos, catalogo.detallar_productos_panel, ProductoPanelResumenSerializer
        )

    def post(self, request):
        datos = validar(CrearProductoSerializer, request.data)
        variantes = datos.pop("variantes", [])
        detalle = catalogo.crear_producto(datos, variantes, **_autor(request))
        return _producto(detalle, status.HTTP_201_CREATED)


class ProductoView(_Catalogo):
    # Sin DELETE: un producto puede estar en pedidos, así que solo se desactiva.
    http_method_names = ("get", "patch", "head", "options")

    def get(self, request, producto_id):
        return _producto(catalogo.obtener_producto_panel(producto_id))

    def patch(self, request, producto_id):
        datos = validar(ProductoEntradaSerializer, request.data, parcial=True)
        return _producto(catalogo.editar_producto(producto_id, datos, **_autor(request)))


# Variantes


class VariantesView(_Catalogo):
    http_method_names = ("post", "options")

    def post(self, request, producto_id):
        datos = validar(VarianteEntradaSerializer, request.data)
        detalle = catalogo.crear_variante(producto_id, datos, **_autor(request))
        return _producto(detalle, status.HTTP_201_CREATED)


class VarianteView(_Catalogo):
    http_method_names = ("patch", "options")

    def patch(self, request, producto_id, variante_id):
        datos = validar(VarianteEntradaSerializer, request.data, parcial=True)
        detalle = catalogo.editar_variante(producto_id, variante_id, datos, **_autor(request))
        return _producto(detalle)


class OrdenVariantesView(_Catalogo):
    http_method_names = ("post", "options")

    def post(self, request, producto_id):
        ids = validar(OrdenSerializer, request.data)["ids"]
        return _producto(catalogo.reordenar_variantes(producto_id, ids, **_autor(request)))


# Imágenes


class ImagenesView(_Catalogo):
    http_method_names = ("post", "options")
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, producto_id):
        datos = validar(SubirImagenSerializer, request.data)
        detalle = catalogo.subir_imagen(
            producto_id,
            datos["imagen"],
            datos["texto_alternativo"],
            es_principal=datos.get("es_principal", False),
            **_autor(request),
        )
        return _producto(detalle, status.HTTP_201_CREATED)


class ImagenView(_Catalogo):
    http_method_names = ("patch", "delete", "options")

    def patch(self, request, producto_id, imagen_id):
        datos = validar(EditarImagenSerializer, request.data, parcial=True)
        return _producto(catalogo.editar_imagen(producto_id, imagen_id, datos, **_autor(request)))

    def delete(self, request, producto_id, imagen_id):
        return _producto(catalogo.eliminar_imagen(producto_id, imagen_id, **_autor(request)))


class OrdenImagenesView(_Catalogo):
    http_method_names = ("post", "options")

    def post(self, request, producto_id):
        ids = validar(OrdenSerializer, request.data)["ids"]
        return _producto(catalogo.reordenar_imagenes(producto_id, ids, **_autor(request)))
