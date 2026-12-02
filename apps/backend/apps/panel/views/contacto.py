from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from apps.auditoria import services as auditoria
from apps.contacto import services as contacto
from apps.panel.serializers import (
    CambiarEstadoMensajeSerializer,
    FiltrosMensajesSerializer,
    MensajeDetalleSerializer,
    MensajeEnListaSerializer,
    ResumenMensajesSerializer,
)
from apps.panel.views.comun import VistaPanel, paginar, validar
from apps.usuarios import services as usuarios
from apps.usuarios.permisos import TieneCapacidad


def _obtener(mensaje_id):
    mensaje = contacto.obtener_mensaje(mensaje_id)
    if mensaje is None:
        raise NotFound("No existe un mensaje con ese id.")
    return mensaje


def _detalle(mensaje):
    atendido = mensaje.atendido_por_id
    mensaje.atendido_por = (
        usuarios.obtener_emails_por_ids({atendido}).get(atendido) if atendido else None
    )
    mensaje.enlace_whatsapp = usuarios.enlace_whatsapp(mensaje.telefono)
    return Response(MensajeDetalleSerializer(mensaje).data)


class _Contacto(VistaPanel):
    permission_classes = (TieneCapacidad(usuarios.CONTACTO_GESTIONAR),)


class MensajesView(_Contacto):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        filtros = validar(FiltrosMensajesSerializer, request.query_params)
        consulta = {"asunto": filtros.get("asunto"), "busqueda": filtros.get("q", "")}
        return paginar(
            self,
            contacto.listar_mensajes({**consulta, "estado": filtros.get("estado")}),
            list,
            MensajeEnListaSerializer,
            conteos=contacto.contar_por_estado(consulta),
        )


class ResumenView(_Contacto):
    http_method_names = ("get", "head", "options")

    def get(self, request):
        return Response(ResumenMensajesSerializer({"nuevos": contacto.contar_nuevos()}).data)


class MensajeView(_Contacto):
    http_method_names = ("get", "head", "options")

    def get(self, request, mensaje_id):
        return _detalle(_obtener(mensaje_id))


class AbrirMensajeView(_Contacto):
    """El panel lo llama al abrir un mensaje: si era nuevo, pasa a "en atención"."""

    http_method_names = ("post", "options")

    def post(self, request, mensaje_id):
        mensaje = contacto.abrir_mensaje(
            _obtener(mensaje_id), request.user.pk, ip=auditoria.ip_de(request)
        )
        return _detalle(mensaje)


class EstadoMensajeView(_Contacto):
    http_method_names = ("post", "options")

    def post(self, request, mensaje_id):
        datos = validar(CambiarEstadoMensajeSerializer, request.data)
        mensaje = contacto.cambiar_estado(
            _obtener(mensaje_id),
            datos["estado"],
            request.user.pk,
            nota=datos.get("nota_interna"),
            ip=auditoria.ip_de(request),
        )
        return _detalle(mensaje)
