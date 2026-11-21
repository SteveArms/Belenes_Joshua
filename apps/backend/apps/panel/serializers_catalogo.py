from rest_framework import serializers

from apps.catalogo.services import ORDENES_PANEL

BOOLEANOS = {"true": True, "false": False}


def _monto(**kwargs):
    return serializers.DecimalField(max_digits=10, decimal_places=2, **kwargs)


def _medida():
    return serializers.DecimalField(
        max_digits=6, decimal_places=1, required=False, allow_null=True, min_value=0
    )


def _texto(max_length, **kwargs):
    return serializers.CharField(max_length=max_length, required=False, allow_blank=True, **kwargs)


class _BooleanoOpcional(serializers.ChoiceField):
    """En la query string "true" o "false"; si no se envía, None (sin filtrar)."""

    def __init__(self, **kwargs):
        super().__init__(choices=list(BOOLEANOS), required=False, **kwargs)

    def to_internal_value(self, dato):
        return BOOLEANOS[super().to_internal_value(str(dato).lower())]


# Categorías


class CategoriaEntradaSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=100)
    padre_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    descripcion = _texto(2000)
    orden = serializers.IntegerField(min_value=0, max_value=32767, required=False)
    es_destacada = serializers.BooleanField(required=False)
    activa = serializers.BooleanField(required=False)


class SubcategoriaPanelSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    padre_id = serializers.IntegerField(allow_null=True)
    descripcion = serializers.CharField()
    orden = serializers.IntegerField()
    es_destacada = serializers.BooleanField()
    activa = serializers.BooleanField()
    cantidad_productos = serializers.IntegerField()


class CategoriaPanelSerializer(SubcategoriaPanelSerializer):
    subcategorias = SubcategoriaPanelSerializer(many=True)


# Productos


class FiltrosProductosPanelSerializer(serializers.Serializer):
    q = serializers.CharField(max_length=100, required=False, allow_blank=True)
    categoria = serializers.IntegerField(min_value=1, required=False)
    activo = _BooleanoOpcional()
    destacado = _BooleanoOpcional()
    sin_stock = _BooleanoOpcional()
    orden = serializers.ChoiceField(choices=list(ORDENES_PANEL), required=False)


class VarianteEntradaSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=50)
    sku = _texto(64)
    precio = _monto(min_value=0)
    precio_anterior = _monto(required=False, allow_null=True, min_value=0)
    alto_cm = _medida()
    ancho_cm = _medida()
    orden = serializers.IntegerField(min_value=0, max_value=32767, required=False)
    activa = serializers.BooleanField(required=False)


class ProductoEntradaSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=150)
    # Vacío: se genera a partir del nombre.
    slug = serializers.SlugField(max_length=170, required=False, allow_blank=True)
    categoria_id = serializers.IntegerField(min_value=1)
    descripcion = _texto(5000)
    descripcion_corta = _texto(200)
    es_destacado = serializers.BooleanField(required=False)
    activo = serializers.BooleanField(required=False)
    disponible_desde = serializers.DateField(required=False, allow_null=True)
    disponible_hasta = serializers.DateField(required=False, allow_null=True)


class CrearProductoSerializer(ProductoEntradaSerializer):
    variantes = VarianteEntradaSerializer(many=True, required=False)


class ResumenCatalogoSerializer(serializers.Serializer):
    total_productos = serializers.IntegerField()
    activos = serializers.IntegerField()
    con_stock_bajo = serializers.IntegerField()
    valorizacion = serializers.DecimalField(max_digits=14, decimal_places=2)


class ProductoPanelResumenSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    sku = serializers.CharField(allow_null=True)
    miniatura_url = serializers.CharField(allow_null=True)
    categoria_id = serializers.IntegerField()
    categoria_ruta = serializers.CharField()
    precio_min = _monto(allow_null=True)
    precio_max = _monto(allow_null=True)
    cantidad_tamanos = serializers.IntegerField()
    stock_total = serializers.IntegerField()
    estado_stock = serializers.CharField()
    activo = serializers.BooleanField()
    es_destacado = serializers.BooleanField()


class VariantePanelSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    sku = serializers.CharField()
    precio = _monto()
    precio_anterior = _monto(allow_null=True)
    alto_cm = serializers.DecimalField(max_digits=6, decimal_places=1, allow_null=True)
    ancho_cm = serializers.DecimalField(max_digits=6, decimal_places=1, allow_null=True)
    orden = serializers.IntegerField()
    activa = serializers.BooleanField()
    stock = serializers.IntegerField()


class ImagenPanelSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    url = serializers.CharField()
    public_id = serializers.CharField()
    texto_alternativo = serializers.CharField()
    orden = serializers.IntegerField()
    es_principal = serializers.BooleanField()


class ProductoPanelDetalleSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    categoria_id = serializers.IntegerField()
    categoria_ruta = serializers.CharField()
    descripcion = serializers.CharField()
    descripcion_corta = serializers.CharField()
    es_destacado = serializers.BooleanField()
    activo = serializers.BooleanField()
    disponible_desde = serializers.DateField(allow_null=True)
    disponible_hasta = serializers.DateField(allow_null=True)
    fecha_creacion = serializers.DateTimeField()
    fecha_actualizacion = serializers.DateTimeField()
    stock_total = serializers.IntegerField()
    variantes = VariantePanelSerializer(many=True)
    imagenes = ImagenPanelSerializer(many=True)


class OrdenSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.IntegerField(min_value=1), max_length=200)


# Imágenes


class SubirImagenSerializer(serializers.Serializer):
    imagen = serializers.FileField()
    texto_alternativo = serializers.CharField(max_length=255)
    es_principal = serializers.BooleanField(required=False)


class EditarImagenSerializer(serializers.Serializer):
    texto_alternativo = serializers.CharField(max_length=255, required=False)
    es_principal = serializers.BooleanField(required=False)
