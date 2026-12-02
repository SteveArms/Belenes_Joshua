from rest_framework import serializers

from apps.contacto import services as contacto
from apps.facturacion.models import EstadoPedido
from apps.inventario.models import TipoMovimiento
from apps.inventario.serializers import ESTADOS_FILTRO


def _monto(**kwargs):
    return serializers.DecimalField(max_digits=12, decimal_places=2, **kwargs)


def _busqueda():
    return serializers.CharField(max_length=100, required=False, allow_blank=True)


# Pedidos


class FiltrosPedidosSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=EstadoPedido.choices, required=False)
    q = _busqueda()


class PedidoPanelEnListaSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    nombre_completo = serializers.CharField()
    telefono = serializers.CharField()
    estado = serializers.CharField()
    estado_nombre = serializers.CharField(source="get_estado_display")
    metodo_entrega = serializers.CharField()
    metodo_entrega_nombre = serializers.CharField(source="get_metodo_entrega_display")
    total = _monto()
    fecha_creacion = serializers.DateTimeField()
    expira_en = serializers.DateTimeField(allow_null=True)


class LineaPanelSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    imagen_url = serializers.CharField()
    nombre_producto = serializers.CharField()
    tamano = serializers.CharField(source="nombre_variante")
    sku = serializers.CharField()
    cantidad = serializers.IntegerField()
    precio_unitario = _monto()
    subtotal = _monto()


class CambioHistorialSerializer(serializers.Serializer):
    fecha = serializers.DateTimeField()
    estado_anterior = serializers.CharField()
    estado_nuevo = serializers.CharField()
    estado_nuevo_nombre = serializers.CharField(source="get_estado_nuevo_display")
    comentario = serializers.CharField()
    cambiado_por = serializers.CharField(allow_null=True)


class TransicionSerializer(serializers.Serializer):
    estado = serializers.CharField()
    nombre = serializers.CharField()
    requiere_motivo = serializers.BooleanField()


class PedidoPanelSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    estado = serializers.CharField()
    estado_nombre = serializers.CharField(source="get_estado_display")
    fecha_creacion = serializers.DateTimeField()
    expira_en = serializers.DateTimeField(allow_null=True)
    motivo_cancelacion = serializers.CharField()
    nombre_completo = serializers.CharField()
    telefono = serializers.CharField()
    email = serializers.CharField()
    notas = serializers.CharField()
    usuario_id = serializers.IntegerField(allow_null=True)
    metodo_entrega = serializers.CharField()
    metodo_entrega_nombre = serializers.CharField(source="get_metodo_entrega_display")
    entrega = serializers.CharField()
    direccion = serializers.CharField()
    distrito = serializers.CharField()
    referencia = serializers.CharField()
    lineas = LineaPanelSerializer(many=True)
    subtotal = _monto()
    costo_envio = _monto()
    total = _monto()
    historial = CambioHistorialSerializer(many=True, source="historial_con_autor")
    enlace_whatsapp = serializers.CharField()
    transiciones_permitidas = TransicionSerializer(many=True)


class CambiarEstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=EstadoPedido.choices)
    motivo = serializers.CharField(max_length=255, required=False, allow_blank=True)


# Inventario


class FiltrosStockPanelSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=list(ESTADOS_FILTRO), required=False)
    q = _busqueda()
    variante = serializers.IntegerField(min_value=1, required=False)


class FiltrosMovimientosPanelSerializer(serializers.Serializer):
    variante = serializers.IntegerField(min_value=1, required=False)
    tipo = serializers.ChoiceField(choices=TipoMovimiento.choices, required=False)
    q = _busqueda()


class MovimientoPanelSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    fecha = serializers.DateTimeField()
    variante_id = serializers.IntegerField()
    producto = serializers.CharField(allow_null=True)
    tamano = serializers.CharField(allow_null=True)
    tipo = serializers.CharField()
    tipo_nombre = serializers.CharField()
    cantidad = serializers.IntegerField()
    stock_resultante = serializers.IntegerField()
    motivo = serializers.CharField()
    referencia = serializers.CharField()
    usuario = serializers.CharField(allow_null=True)


class StockPanelSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    producto = serializers.CharField(allow_null=True)
    tamano = serializers.CharField(allow_null=True)
    sku = serializers.CharField(allow_null=True)
    imagen_url = serializers.CharField(allow_null=True)
    disponible = serializers.IntegerField()
    reservado = serializers.IntegerField()
    vendible = serializers.IntegerField()
    umbral_stock_bajo = serializers.IntegerField()
    estado = serializers.CharField()


class ResumenInventarioSerializer(serializers.Serializer):
    total_variantes = serializers.IntegerField()
    agotados = serializers.IntegerField()
    stock_bajo = serializers.IntegerField()


class UmbralSerializer(serializers.Serializer):
    umbral_stock_bajo = serializers.IntegerField(min_value=0, max_value=100000)


# Clientes


class FiltrosClientesSerializer(serializers.Serializer):
    q = _busqueda()


class ClienteSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    iniciales = serializers.CharField()
    email = serializers.CharField()
    telefono = serializers.CharField()
    fecha_registro = serializers.DateTimeField()


class DireccionPrincipalSerializer(serializers.Serializer):
    nombre_destinatario = serializers.CharField()
    direccion = serializers.CharField()
    ciudad = serializers.CharField()
    departamento = serializers.CharField()
    referencia = serializers.CharField()
    telefono = serializers.CharField()


class PedidoDeClienteSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    estado = serializers.CharField()
    estado_nombre = serializers.CharField(source="get_estado_display")
    total = _monto()
    fecha_creacion = serializers.DateTimeField()


class ClienteDetalleSerializer(ClienteSerializer):
    direccion_principal = DireccionPrincipalSerializer(allow_null=True)
    enlace_whatsapp = serializers.CharField(allow_null=True)
    total_gastado = _monto()
    cantidad_pedidos = serializers.IntegerField()
    pedidos_entregados = serializers.IntegerField()
    pedidos = PedidoDeClienteSerializer(many=True)


# Métricas


class PedidosMetricaSerializer(serializers.Serializer):
    pendientes = serializers.IntegerField()
    urgentes = serializers.IntegerField()
    horas_urgente = serializers.IntegerField()


class PuntoSerieSerializer(serializers.Serializer):
    fecha = serializers.DateField()
    total = _monto()
    promedio_movil = _monto()


class SerieSerializer(serializers.Serializer):
    dias = serializers.IntegerField()
    desde = serializers.DateField()
    hasta = serializers.DateField()
    total = _monto()
    ventana_promedio = serializers.IntegerField()
    puntos = PuntoSerieSerializer(many=True)


class VentasMetricaSerializer(serializers.Serializer):
    hoy = _monto()
    ayer = _monto()
    variacion_porcentaje = serializers.FloatField(allow_null=True)
    mes = _monto()
    meta_mensual = _monto(allow_null=True)
    porcentaje_meta = serializers.FloatField(allow_null=True)
    serie_30_dias = SerieSerializer()
    serie_7_dias = SerieSerializer()


class StockBajoSerializer(serializers.Serializer):
    variante_id = serializers.IntegerField()
    producto = serializers.CharField(allow_null=True)
    tamano = serializers.CharField(allow_null=True)
    restantes = serializers.IntegerField(source="vendible")
    minimo = serializers.IntegerField(source="umbral_stock_bajo")


class InventarioMetricaSerializer(serializers.Serializer):
    stock_bajo = serializers.IntegerField()
    variantes = StockBajoSerializer(many=True)


class ContactoMetricaSerializer(serializers.Serializer):
    nuevos = serializers.IntegerField()


class MetricasSerializer(serializers.Serializer):
    pedidos = PedidosMetricaSerializer(allow_null=True)
    ventas = VentasMetricaSerializer(allow_null=True)
    inventario = InventarioMetricaSerializer(allow_null=True)
    contacto = ContactoMetricaSerializer(allow_null=True)


# Mensajes de contacto

LARGO_EXTRACTO = 140


class FiltrosMensajesSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=contacto.ESTADOS, required=False)
    asunto = serializers.ChoiceField(choices=contacto.ASUNTOS, required=False)
    q = _busqueda()


class MensajeEnListaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    email = serializers.CharField()
    asunto = serializers.CharField()
    asunto_nombre = serializers.CharField(source="get_asunto_display")
    extracto = serializers.SerializerMethodField()
    estado = serializers.CharField()
    estado_nombre = serializers.CharField(source="get_estado_display")
    fecha_creacion = serializers.DateTimeField()

    def get_extracto(self, mensaje):
        texto = " ".join(mensaje.mensaje.split())
        if len(texto) <= LARGO_EXTRACTO:
            return texto
        return texto[: LARGO_EXTRACTO - 1].rstrip() + "…"


class MensajeDetalleSerializer(MensajeEnListaSerializer):
    telefono = serializers.CharField()
    mensaje = serializers.CharField()
    nota_interna = serializers.CharField()
    usuario_id = serializers.IntegerField(allow_null=True)
    atendido_por = serializers.CharField(allow_null=True)
    fecha_actualizacion = serializers.DateTimeField()
    enlace_whatsapp = serializers.CharField(allow_null=True)


class CambiarEstadoMensajeSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=contacto.ESTADOS)
    nota_interna = serializers.CharField(
        max_length=2000, required=False, allow_blank=True, trim_whitespace=True
    )


class ResumenMensajesSerializer(serializers.Serializer):
    nuevos = serializers.IntegerField()
