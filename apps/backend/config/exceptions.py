"""Formatea los errores de la API como {"error", "detalle"} (AGENTS.md §5)."""

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework.views import exception_handler

CODIGOS = {
    "not_authenticated": "no_autenticado",
    "authentication_failed": "autenticacion_fallida",
    "token_not_valid": "token_invalido",
    "permission_denied": "permiso_denegado",
    "not_found": "no_encontrado",
    "method_not_allowed": "metodo_no_permitido",
    "not_acceptable": "no_aceptable",
    "unsupported_media_type": "tipo_de_contenido_no_soportado",
    "parse_error": "json_invalido",
    "throttled": "demasiadas_solicitudes",
    "invalid": "datos_invalidos",
    "error": "error_del_servidor",
}

DETALLES = {
    "no_autenticado": "Debes iniciar sesión.",
    "token_invalido": "La sesión no es válida o expiró.",
    "datos_invalidos": "Revisa los datos enviados.",
}


def _primer_mensaje(detalle):
    if isinstance(detalle, dict):
        if "detail" in detalle:
            return _primer_mensaje(detalle["detail"])
        detalle = next(iter(detalle.values()), "")
    if isinstance(detalle, list):
        detalle = detalle[0] if detalle else ""
    return str(detalle)


def manejar_excepcion(exc, context):
    respuesta = exception_handler(exc, context)
    if respuesta is None:
        return None

    # DRF convierte estas excepciones de Django, pero `exc` sigue siendo la original.
    if isinstance(exc, Http404):
        codigo_drf = "not_found"
    elif isinstance(exc, PermissionDenied):
        codigo_drf = "permission_denied"
    else:
        codigo_drf = getattr(exc, "default_code", "error")
    codigo = CODIGOS.get(codigo_drf, codigo_drf)
    cuerpo = {"error": codigo}

    if codigo == "datos_invalidos":
        cuerpo["detalle"] = DETALLES[codigo]
        cuerpo["campos"] = respuesta.data
    else:
        cuerpo["detalle"] = DETALLES.get(codigo) or _primer_mensaje(respuesta.data)

    respuesta.data = cuerpo
    return respuesta
