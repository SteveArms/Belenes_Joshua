from rest_framework import serializers


def _precio(**opciones):
    return serializers.DecimalField(max_digits=12, decimal_places=2, **opciones)


class ImagenSerializer(serializers.Serializer):
    url = serializers.CharField()
    texto_alternativo = serializers.CharField()


class ItemResumenSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    variante_id = serializers.IntegerField()
    producto_nombre = serializers.CharField()
    producto_slug = serializers.CharField()
    variante_nombre = serializers.CharField()
    variante_slug = serializers.CharField()
    imagen = ImagenSerializer(allow_null=True)
    precio_actual = _precio(allow_null=True)
    precio_al_agregar = _precio()
    cantidad = serializers.IntegerField()
    subtotal = _precio()
    avisos = serializers.ListField(child=serializers.CharField())
    cantidad_maxima = serializers.IntegerField()


class ResumenCarritoSerializer(serializers.Serializer):
    items = ItemResumenSerializer(many=True)
    total_unidades = serializers.IntegerField()
    subtotal = _precio()
    puede_continuar = serializers.BooleanField()


# La cantidad solo se valida como entero: el rango lo revisa services y responde
# "cantidad_invalida".
class AgregarItemSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField()


class ActualizarCantidadSerializer(serializers.Serializer):
    cantidad = serializers.IntegerField()
