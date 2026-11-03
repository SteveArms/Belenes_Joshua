"""
Interfaz pública del módulo usuarios (Registro, login, perfiles y direcciones).

Otros módulos solo deben comunicarse con usuarios a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.db import transaction
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.tokens import RefreshToken

from apps.usuarios.exceptions import CredencialesInvalidas, SesionInvalida
from apps.usuarios.models import Direccion


def autenticar_usuario(email, password, request=None):
    """
    Lanza CredencialesInvalidas con el mismo mensaje tanto si el email no existe
    como si la contraseña falla o la cuenta está inactiva, para no revelar qué
    emails están registrados.
    """
    usuario = authenticate(request, email=email, password=password)
    if usuario is None:
        raise CredencialesInvalidas()
    return usuario


def generar_tokens(usuario):
    refresh = RefreshToken.for_user(usuario)
    if jwt_settings.UPDATE_LAST_LOGIN:
        update_last_login(None, usuario)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def rotar_tokens(refresh_crudo):
    """El refresh usado queda en la blacklist (BLACKLIST_AFTER_ROTATION) y no se puede reutilizar."""
    if not refresh_crudo:
        raise SesionInvalida()
    serializer = TokenRefreshSerializer(data={"refresh": refresh_crudo})
    try:
        serializer.is_valid(raise_exception=True)
    except (TokenError, AuthenticationFailed, ValidationError) as error:
        raise SesionInvalida() from error
    datos = serializer.validated_data
    return {"access": datos["access"], "refresh": datos.get("refresh", refresh_crudo)}


def revocar_refresh(refresh_crudo):
    if not refresh_crudo:
        return
    try:
        RefreshToken(refresh_crudo).blacklist()
    except TokenError:
        pass


def _opciones_cookie(path, duracion):
    opciones = settings.AUTH_COOKIES
    return {
        "max_age": int(duracion.total_seconds()),
        "path": path,
        "httponly": opciones["HTTPONLY"],
        "samesite": opciones["SAMESITE"],
        "secure": opciones["SECURE"],
    }


def establecer_cookies_auth(response, tokens):
    opciones = settings.AUTH_COOKIES
    response.set_cookie(
        opciones["ACCESS_NOMBRE"],
        tokens["access"],
        **_opciones_cookie(opciones["ACCESS_PATH"], jwt_settings.ACCESS_TOKEN_LIFETIME),
    )
    response.set_cookie(
        opciones["REFRESH_NOMBRE"],
        tokens["refresh"],
        **_opciones_cookie(opciones["REFRESH_PATH"], jwt_settings.REFRESH_TOKEN_LIFETIME),
    )
    return response


def eliminar_cookies_auth(response):
    # El navegador solo borra la cookie si el path coincide con el de su creación.
    opciones = settings.AUTH_COOKIES
    response.delete_cookie(
        opciones["ACCESS_NOMBRE"], path=opciones["ACCESS_PATH"], samesite=opciones["SAMESITE"]
    )
    response.delete_cookie(
        opciones["REFRESH_NOMBRE"], path=opciones["REFRESH_PATH"], samesite=opciones["SAMESITE"]
    )
    return response


@transaction.atomic
def marcar_direccion_principal(usuario_id, direccion_id):
    """Lanza Direccion.DoesNotExist si la dirección no pertenece al usuario."""
    direcciones = Direccion.objects.filter(usuario_id=usuario_id)
    # Se bloquean todas las direcciones del usuario para que dos peticiones
    # simultáneas no terminen dejando dos principales.
    bloqueadas = {d.pk: d for d in direcciones.select_for_update()}
    direccion = bloqueadas.get(direccion_id)
    if direccion is None:
        raise Direccion.DoesNotExist("La dirección no existe o no pertenece al usuario.")
    if direccion.es_principal:
        return direccion

    direcciones.filter(es_principal=True).update(es_principal=False)
    direccion.es_principal = True
    direccion.save(update_fields=["es_principal"])
    return direccion
