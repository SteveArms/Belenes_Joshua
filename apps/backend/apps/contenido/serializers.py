from rest_framework import serializers

from apps.contenido.models import (
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PaginaNosotros,
    PasoProceso,
    ValorMarca,
)
from apps.core.imagenes import url_optimizada


def _imagen(imagen, texto_alternativo):
    if not imagen:
        return None
    return {"url": url_optimizada(imagen), "texto_alternativo": texto_alternativo}


class _ConImagenSerializer(serializers.ModelSerializer):
    imagen = serializers.SerializerMethodField()

    def get_imagen(self, objeto):
        return _imagen(objeto.imagen, objeto.texto_alternativo)


class ValorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ValorMarca
        fields = ("id", "titulo", "descripcion", "icono")


class PasoSerializer(_ConImagenSerializer):
    class Meta:
        model = PasoProceso
        fields = ("id", "antetitulo", "titulo", "descripcion", "imagen")


class MaterialSerializer(_ConImagenSerializer):
    class Meta:
        model = MaterialTecnica
        fields = ("id", "antetitulo", "titulo", "descripcion", "icono", "imagen")


class CifraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cifra
        fields = ("id", "valor", "etiqueta", "descripcion")


class MiembroSerializer(_ConImagenSerializer):
    class Meta:
        model = MiembroEquipo
        fields = ("id", "nombre", "cargo", "biografia", "cita", "es_destacado", "imagen")


class CifrasSerializer(serializers.Serializer):
    historia = CifraSerializer(many=True)
    franja = CifraSerializer(many=True)
    fundador = CifraSerializer(many=True)


class PaginaSerializer(serializers.ModelSerializer):
    imagen_portada = serializers.SerializerMethodField()
    puntos_llamada_accion = serializers.SerializerMethodField()

    class Meta:
        model = PaginaNosotros
        exclude = ("id", "texto_alternativo_portada")

    def get_imagen_portada(self, pagina):
        return _imagen(pagina.imagen_portada, pagina.texto_alternativo_portada)

    def get_puntos_llamada_accion(self, pagina):
        lineas = pagina.puntos_llamada_accion.splitlines()
        return [linea.strip() for linea in lineas if linea.strip()]


class ContenidoNosotrosSerializer(serializers.Serializer):
    pagina = PaginaSerializer()
    valores = ValorSerializer(many=True)
    pasos = PasoSerializer(many=True)
    materiales = MaterialSerializer(many=True)
    cifras = CifrasSerializer()
    equipo = MiembroSerializer(many=True)
