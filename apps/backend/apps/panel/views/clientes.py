from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from apps.facturacion import services as facturacion
from apps.panel.serializers import (
    ClienteDetalleSerializer,
    ClienteSerializer,
    FiltrosClientesSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad


class _Clientes(VistaPanel):
    permission_classes = (TieneCapacidad(usuarios.CLIENTES_VER),)
    http_method_names = ("get", "head", "options")


class ClientesView(_Clientes):
    def get(self, request):
        filtros = validar(FiltrosClientesSerializer, request.query_params)
        clientes = usuarios.filtrar_clientes(filtros.get("q", ""))
        return paginar(
            self,
            clientes,
            usuarios.detallar_clientes,
            ClienteSerializer,
            total_registrados=usuarios.contar_clientes(),
        )


class ClienteView(_Clientes):
    def get(self, request, cliente_id):
        cliente = usuarios.obtener_cliente(cliente_id)
        if cliente is None:
            raise NotFound("No existe un cliente con ese id.")
        compras = facturacion.resumir_compras_de_usuario(cliente.id)
        datos = {
            **vars(cliente),
            "direccion_principal": usuarios.obtener_direccion_principal(cliente.id),
            "enlace_whatsapp": usuarios.enlace_whatsapp(cliente.telefono),
            "total_gastado": compras.total_gastado,
            "cantidad_pedidos": compras.cantidad_pedidos,
            "pedidos_entregados": compras.pedidos_entregados,
            "pedidos": compras.pedidos,
        }
        return Response(ClienteDetalleSerializer(datos).data)
