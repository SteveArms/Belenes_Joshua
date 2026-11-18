from rest_framework import serializers

from apps.catalogo.services import ORDENES


class CategoriaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    descripcion = serializers.CharField()
    imagen = serializers.CharField(source="imagen_url", allow_null=True)


class CategoriaArbolSerializer(CategoriaSerializer):
    subcategorias = CategoriaSerializer(many=True)


class TamanoSerializer(serializers.Serializer):
    nombre = serializers.CharField()
    slug = serializers.CharField()


class ImagenSerializer(serializers.Serializer):
    url = serializers.CharField()
    texto_alternativo = serializers.CharField()


def _precio(**opciones):
    return serializers.DecimalField(max_digits=10, decimal_places=2, **opciones)


class VarianteSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    sku = serializers.CharField()
    precio = _precio()
    precio_anterior = _precio(allow_null=True)
    porcentaje_descuento = serializers.IntegerField(allow_null=True)
    alto_cm = serializers.DecimalField(max_digits=6, decimal_places=1, allow_null=True)
    ancho_cm = serializers.DecimalField(max_digits=6, decimal_places=1, allow_null=True)


class ProductoResumenSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    precio_desde = _precio()
    precio_anterior = _precio(allow_null=True)
    porcentaje_descuento = serializers.IntegerField(allow_null=True)
    tiene_varios_tamanos = serializers.BooleanField()
    variante_unica_id = serializers.SerializerMethodField()
    imagen_principal = ImagenSerializer(allow_null=True)
    categoria = serializers.SerializerMethodField()

    def get_variante_unica_id(self, producto):
        # Permite agregar al carrito desde la tarjeta sin pasar por el detalle.
        return producto.variantes[0].id if len(producto.variantes) == 1 else None

    def get_categoria(self, producto):
        padre = producto.categoria_padre
        return {
            "nombre": producto.categoria_nombre,
            "slug": producto.categoria_slug,
            "padre": {"nombre": padre.nombre, "slug": padre.slug} if padre else None,
        }


class ProductoDetalleSerializer(ProductoResumenSerializer):
    descripcion = serializers.CharField()
    descripcion_corta = serializers.CharField()
    imagenes = ImagenSerializer(many=True)
    variantes = VarianteSerializer(many=True)


class FiltrosProductosSerializer(serializers.Serializer):
    categoria = serializers.SlugField(required=False)
    tamano = serializers.SlugField(max_length=50, required=False)
    precio_min = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0, required=False
    )
    precio_max = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0, required=False
    )
    q = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")
    con_descuento = serializers.BooleanField(required=False, default=False)
    orden = serializers.ChoiceField(choices=list(ORDENES), required=False, default="recientes")
    pagina = serializers.IntegerField(min_value=1, required=False, default=1)

    def validate(self, datos):
        minimo, maximo = datos.get("precio_min"), datos.get("precio_max")
        if minimo is not None and maximo is not None and minimo > maximo:
            raise serializers.ValidationError(
                {"precio_min": "El precio mínimo no puede ser mayor que el máximo."}
            )
        return datos


class FiltrosCategoriasSerializer(serializers.Serializer):
    destacadas = serializers.BooleanField(required=False, default=False)
