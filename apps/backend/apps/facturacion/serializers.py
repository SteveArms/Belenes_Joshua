from rest_framework import serializers

from apps.facturacion import services
from apps.facturacion.models import EstadoPedido, MetodoEntrega


def _monto():
    return serializers.DecimalField(max_digits=12, decimal_places=2)


def _texto(max_length):
    return serializers.CharField(
        max_length=max_length, required=False, allow_blank=True, trim_whitespace=True
    )


class CrearPedidoSerializer(serializers.Serializer):
    nombre_completo = _texto(150)
    telefono = _texto(20)
    email = _texto(254)
    notas = _texto(500)
    metodo_entrega = serializers.ChoiceField(choices=MetodoEntrega.choices)
    direccion = _texto(255)
    distrito = _texto(100)
    referencia = _texto(255)


class LineaPedidoSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    nombre_producto = serializers.CharField()
    nombre_variante = serializers.CharField()
    sku = serializers.CharField()
    imagen_url = serializers.CharField()
    precio_unitario = _monto()
    cantidad = serializers.IntegerField()
    subtotal = _monto()


class ResumenPedidoSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    estado = serializers.CharField()
    estado_nombre = serializers.CharField(source="get_estado_display")
    metodo_entrega = serializers.CharField()
    metodo_entrega_nombre = serializers.CharField(source="get_metodo_entrega_display")
    total = _monto()
    fecha_creacion = serializers.DateTimeField()


class PedidoEnListaSerializer(ResumenPedidoSerializer):
    enlace_whatsapp = serializers.SerializerMethodField()

    def get_enlace_whatsapp(self, pedido):
        if pedido.estado != EstadoPedido.PENDIENTE:
            return None
        return services.obtener_enlace_whatsapp(pedido)


class PedidoSerializer(ResumenPedidoSerializer):
    nombre_completo = serializers.CharField()
    telefono = serializers.CharField()
    email = serializers.CharField()
    notas = serializers.CharField()
    direccion = serializers.CharField()
    distrito = serializers.CharField()
    referencia = serializers.CharField()
    lineas = LineaPedidoSerializer(many=True)
    subtotal = _monto()
    costo_envio = _monto()
    expira_en = serializers.DateTimeField(allow_null=True)
    motivo_cancelacion = serializers.CharField()


class ConfiguracionPublicaSerializer(serializers.Serializer):
    costo_envio_domicilio = _monto()
    direccion_local = serializers.CharField()
    horario_atencion = serializers.CharField()
    referencia_local = serializers.CharField()
    horas_reserva = serializers.IntegerField()
    numero_whatsapp = serializers.CharField()
    telefono_contacto = serializers.CharField()
    email_contacto = serializers.CharField()
    url_facebook = serializers.CharField()
    url_instagram = serializers.CharField()
    url_tiktok = serializers.CharField()
    url_mapa_embed = serializers.CharField()
    url_google_maps = serializers.CharField()


class CostoEntregaSerializer(serializers.Serializer):
    costo_envio = _monto()
    total = _monto()


class EntregasSerializer(serializers.Serializer):
    recojo_local = CostoEntregaSerializer()
    envio_domicilio = CostoEntregaSerializer()


class CotizacionSerializer(serializers.Serializer):
    subtotal = _monto()
    entregas = EntregasSerializer()
