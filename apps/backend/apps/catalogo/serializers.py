from rest_framework import serializers

from apps.catalogo.services import ORDENES


class CategoriaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    descripcion = serializers.CharField()
    imagen = serializers.CharField(source="imagen_url", allow_null=True)


class ImagenSerializer(serializers.Serializer):
    url = serializers.CharField()
    texto_alternativo = serializers.CharField()


class ProductoResumenSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    precio = serializers.DecimalField(max_digits=10, decimal_places=2)
    precio_anterior = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    porcentaje_descuento = serializers.IntegerField(allow_null=True)
    imagen_principal = ImagenSerializer(allow_null=True)
    categoria = serializers.SerializerMethodField()

    def get_categoria(self, producto):
        return {"nombre": producto.categoria_nombre, "slug": producto.categoria_slug}


class ProductoDetalleSerializer(ProductoResumenSerializer):
    descripcion = serializers.CharField()
    descripcion_corta = serializers.CharField()
    imagenes = ImagenSerializer(many=True)


class FiltrosProductosSerializer(serializers.Serializer):
    categoria = serializers.SlugField(required=False)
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
