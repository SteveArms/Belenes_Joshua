from rest_framework import serializers

from apps.inventario.models import EstadoStock, MovimientoInventario, TipoMovimiento

MAXIMO_IDS = 50

ESTADOS_FILTRO = {
    "agotado": EstadoStock.AGOTADO,
    "bajo": EstadoStock.STOCK_BAJO,
    "ok": EstadoStock.OK,
}


class IdsSerializer(serializers.Serializer):
    ids = serializers.CharField(max_length=1000)

    def validate_ids(self, valor):
        partes = [parte.strip() for parte in valor.split(",") if parte.strip()]
        if not partes or not all(parte.isdigit() for parte in partes):
            raise serializers.ValidationError(
                "Envía ids numéricos separados por comas, por ejemplo ?ids=1,2,3."
            )
        ids = list(dict.fromkeys(int(parte) for parte in partes))
        if len(ids) > MAXIMO_IDS:
            raise serializers.ValidationError(f"Envía como máximo {MAXIMO_IDS} ids por petición.")
        return ids


class DisponibilidadVarianteSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    estado = serializers.CharField()
    cantidad_maxima = serializers.IntegerField()


class FiltrosStockSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=list(ESTADOS_FILTRO), required=False)


class StockAdminSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    producto = serializers.CharField(allow_null=True)
    variante = serializers.CharField(allow_null=True)
    sku = serializers.CharField(allow_null=True)
    disponible = serializers.IntegerField()
    reservada = serializers.IntegerField()
    vendible = serializers.IntegerField()
    umbral_stock_bajo = serializers.IntegerField()
    estado = serializers.CharField()
    fecha_actualizacion = serializers.DateTimeField()


class FiltrosMovimientosSerializer(serializers.Serializer):
    variante = serializers.IntegerField(min_value=1, required=False)
    tipo = serializers.ChoiceField(choices=TipoMovimiento.choices, required=False)
    desde = serializers.DateField(required=False)
    hasta = serializers.DateField(required=False)

    def validate(self, datos):
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and desde > hasta:
            raise serializers.ValidationError(
                {"desde": "La fecha inicial no puede ser posterior a la final."}
            )
        return datos


class MovimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = MovimientoInventario
        fields = (
            "id",
            "variante_id",
            "tipo",
            "cantidad",
            "stock_resultante",
            "motivo",
            "referencia",
            "usuario_id",
            "fecha",
        )


class _MovimientoManualSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField(min_value=1)
    motivo = serializers.CharField(
        max_length=255,
        error_messages={
            "blank": "Escribe el motivo del movimiento.",
            "required": "Escribe el motivo del movimiento.",
        },
    )


class EntradaSerializer(_MovimientoManualSerializer):
    cantidad = serializers.IntegerField(min_value=1)


class AjusteSerializer(_MovimientoManualSerializer):
    nueva_cantidad = serializers.IntegerField(min_value=0)


class StockSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    disponible = serializers.IntegerField()
    reservada = serializers.IntegerField()
    vendible = serializers.IntegerField()
