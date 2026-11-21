"""
Interfaz pública del módulo auditoria.

Los demás módulos registran aquí lo que hace el personal. Este módulo no
importa a ningún otro para poder usarse desde cualquiera.
"""

from django.core.exceptions import ValidationError
from django.core.validators import validate_ipv46_address
from rest_framework.throttling import BaseThrottle

from apps.auditoria.models import RegistroAuditoria


class Accion:
    INICIO_SESION = "inicio_sesion"
    CREAR = "crear"
    ACTUALIZAR = "actualizar"
    ELIMINAR = "eliminar"
    ACTIVAR = "activar"
    DESACTIVAR = "desactivar"
    REORDENAR = "reordenar"
    CAMBIAR_ESTADO = "cambiar_estado"


def ip_de(request):
    """IP del cliente con la misma regla de proxies (NUM_PROXIES) que el rate limiting."""
    ip = BaseThrottle().get_ident(request)
    try:
        validate_ipv46_address(ip)
    except ValidationError:
        return None
    return ip


def registrar(
    accion,
    modulo,
    *,
    usuario_id=None,
    objeto_tipo="",
    objeto_id="",
    descripcion="",
    datos_antes=None,
    datos_despues=None,
    ip=None,
):
    return RegistroAuditoria.objects.create(
        usuario_id=usuario_id,
        accion=accion,
        modulo=modulo,
        objeto_tipo=objeto_tipo,
        objeto_id="" if objeto_id is None else str(objeto_id),
        descripcion=descripcion[:255],
        datos_antes=datos_antes,
        datos_despues=datos_despues,
        ip=ip,
    )
