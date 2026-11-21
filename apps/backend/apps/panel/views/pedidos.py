from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from apps.auditoria import services as auditoria
from apps.facturacion import services as facturacion
from apps.facturacion.models import EstadoPedido, MetodoEntrega
from apps.panel.serializers import (
    CambiarEstadoSerializer,
    FiltrosPedidosSerializer,
    PedidoPanelEnListaSerializer,
    PedidoPanelSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad


def _obtener(codigo):
    pedido = facturacion.obtener_pedido_panel(codigo)
    if pedido is None:
        raise NotFound("No existe un pedido con ese código.")
    return pedido


def _entrega(pedido):
    if pedido.metodo_entrega == MetodoEntrega.RECOJO_LOCAL:
        return "Recojo en el local"
    return f"{pedido.direccion}, {pedido.distrito}"


def _detalle(pedido):
    historial = list(pedido.historial.all())
    emails = usuarios.obtener_emails_por_ids({c.usuario_id for c in historial if c.usuario_id})
    for cambio in historial:
        cambio.cambiado_por = emails.get(cambio.usuario_id)
    pedido.entrega = _entrega(pedido)
    pedido.historial_con_autor = historial
    pedido.enlace_whatsapp = facturacion.enlace_chat_cliente(pedido)
    pedido.transiciones_permitidas = [
        {
            "estado": estado,
            "nombre": EstadoPedido(estado).label,
            "requiere_motivo": facturacion.requiere_motivo(pedido, estado),
        }
        for estado in facturacion.estados_siguientes(pedido)
    ]
    return PedidoPanelSerializer(pedido).data


class _Pedidos(VistaPanel):
    permission_classes = (TieneCapacidad(usuarios.PEDIDOS_GESTIONAR),)


class PedidosView(_Pedidos):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosPedidosSerializer, request.query_params)
        busqueda = filtros.get("q", "")
        pedidos = facturacion.listar_pedidos_panel(filtros.get("estado"), busqueda)
        return paginar(
            self,
            pedidos,
            list,
            PedidoPanelEnListaSerializer,
            conteos=facturacion.contar_pedidos_por_estado(busqueda),
        )


class PedidoView(_Pedidos):
    http_method_names = ("get", "head", "options")

    def get(self, request, codigo):
        return Response(_detalle(_obtener(codigo)))


class CambiarEstadoView(_Pedidos):
    http_method_names = ("post", "options")

    def post(self, request, codigo):
        datos = validar(CambiarEstadoSerializer, request.data)
        pedido = facturacion.cambiar_estado(
            _obtener(codigo),
            datos["estado"],
            request.user.pk,
            comentario=datos.get("motivo", ""),
            ip=auditoria.ip_de(request),
        )
        return Response(_detalle(_obtener(pedido.codigo)))
