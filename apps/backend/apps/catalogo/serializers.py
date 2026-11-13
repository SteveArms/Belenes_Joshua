from rest_framework import serializers


def _url_absoluta(serializer, url):
    if not url:
        return None
    request = serializer.context.get("request")
    return request.build_absolute_uri(url) if request else url


class CategoriaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    imagen = serializers.SerializerMethodField()

    def get_imagen(self, categoria):
        return _url_absoluta(self, categoria.imagen_url)


class ProductoResumenSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    slug = serializers.CharField()
    precio = serializers.DecimalField(max_digits=10, decimal_places=2)
    precio_anterior = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    porcentaje_descuento = serializers.IntegerField(allow_null=True)
    imagen_principal = serializers.SerializerMethodField()
    categoria = serializers.SerializerMethodField()

    def get_imagen_principal(self, producto):
        imagen = producto.imagen_principal
        if imagen is None:
            return None
        return {
            "url": _url_absoluta(self, imagen.url),
            "texto_alternativo": imagen.texto_alternativo,
        }

    def get_categoria(self, producto):
        return {"nombre": producto.categoria_nombre, "slug": producto.categoria_slug}
