"""
Interfaz pública del módulo usuarios (Registro, login, perfiles y direcciones).

Otros módulos solo deben comunicarse con usuarios a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from dataclasses import dataclass

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.usuarios.exceptions import (
    CredencialesInvalidas,
    DireccionNoEncontrada,
    PasswordActualIncorrecta,
    SesionInvalida,
)
from apps.usuarios.models import Direccion, Usuario, normalizar_email

EMAIL_EN_USO = "Ya existe una cuenta con este email."
CAMPOS_PERFIL = ("first_name", "last_name", "telefono")
CAMPOS_DIRECCION = (
    "nombre_destinatario",
    "direccion",
    "ciudad",
    "departamento",
    "referencia",
    "telefono",
    "es_principal",
)


@dataclass(frozen=True)
class UsuarioDatos:
    id: int
    email: str
    first_name: str
    last_name: str
    telefono: str
    is_active: bool


@dataclass(frozen=True)
class DireccionDatos:
    id: int
    usuario_id: int
    nombre_destinatario: str
    direccion: str
    ciudad: str
    departamento: str
    referencia: str
    telefono: str
    es_principal: bool


def obtener_usuario_por_id(usuario_id):
    """Devuelve UsuarioDatos o None si no existe."""
    usuario = Usuario.objects.filter(pk=usuario_id).first()
    if usuario is None:
        return None
    return UsuarioDatos(
        id=usuario.pk,
        email=usuario.email,
        first_name=usuario.first_name,
        last_name=usuario.last_name,
        telefono=usuario.telefono,
        is_active=usuario.is_active,
    )


def obtener_direccion(usuario_id, direccion_id):
    """Devuelve DireccionDatos o None si no existe o pertenece a otro usuario."""
    direccion = Direccion.objects.filter(pk=direccion_id, usuario_id=usuario_id).first()
    if direccion is None:
        return None
    return DireccionDatos(
        id=direccion.pk,
        usuario_id=direccion.usuario_id,
        **{campo: getattr(direccion, campo) for campo in CAMPOS_DIRECCION},
    )


# Autenticación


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


def revocar_todos_los_refresh(usuario_id):
    pendientes = OutstandingToken.objects.filter(
        user_id=usuario_id, blacklistedtoken__isnull=True
    )
    BlacklistedToken.objects.bulk_create(
        [BlacklistedToken(token=token) for token in pendientes], ignore_conflicts=True
    )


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
    response.set_cookie(
        opciones["SESION_NOMBRE"],
        "1",
        **_opciones_cookie(opciones["SESION_PATH"], jwt_settings.REFRESH_TOKEN_LIFETIME),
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
    response.delete_cookie(
        opciones["SESION_NOMBRE"], path=opciones["SESION_PATH"], samesite=opciones["SAMESITE"]
    )
    return response


# Registro, perfil y contraseña


def _validar_password(password, usuario, campo):
    try:
        validate_password(password, user=usuario)
    except DjangoValidationError as error:
        raise ValidationError({campo: list(error.messages)}) from error


def registrar_usuario(email, password, first_name, last_name):
    email = normalizar_email(email)
    if Usuario.objects.filter(email__iexact=email).exists():
        raise ValidationError({"email": [EMAIL_EN_USO]})

    usuario = Usuario(email=email, first_name=first_name, last_name=last_name)
    _validar_password(password, usuario, campo="password")
    usuario.set_password(password)
    try:
        with transaction.atomic():
            usuario.save()
    except IntegrityError as error:
        # Dos registros simultáneos con el mismo email: lo frena la restricción única.
        raise ValidationError({"email": [EMAIL_EN_USO]}) from error
    return usuario


def actualizar_perfil(usuario, datos):
    campos = [campo for campo in CAMPOS_PERFIL if campo in datos]
    for campo in campos:
        setattr(usuario, campo, datos[campo])
    if campos:
        usuario.save(update_fields=campos)
    return usuario


@transaction.atomic
def cambiar_password(usuario, password_actual, password_nueva):
    """Revoca todos los refresh del usuario y devuelve un par de tokens nuevo para esta sesión."""
    if not usuario.check_password(password_actual):
        raise PasswordActualIncorrecta()
    _validar_password(password_nueva, usuario, campo="password_nueva")
    usuario.set_password(password_nueva)
    usuario.save(update_fields=["password"])
    revocar_todos_los_refresh(usuario.pk)
    return generar_tokens(usuario)


# Direcciones


def listar_direcciones(usuario_id):
    return Direccion.objects.filter(usuario_id=usuario_id)


def _bloquear_usuario(usuario_id):
    # Serializa los cambios de direcciones de un mismo usuario, aunque aún no tenga ninguna,
    # para que dos peticiones simultáneas no dejen dos principales.
    Usuario.objects.select_for_update().filter(pk=usuario_id).first()


def _direccion_del_usuario(usuario_id, direccion_id):
    direccion = listar_direcciones(usuario_id).filter(pk=direccion_id).first()
    if direccion is None:
        raise DireccionNoEncontrada()
    return direccion


def _desmarcar_principal(usuario_id, excepto_id=None):
    listar_direcciones(usuario_id).filter(es_principal=True).exclude(pk=excepto_id).update(
        es_principal=False
    )


@transaction.atomic
def crear_direccion(usuario_id, datos):
    _bloquear_usuario(usuario_id)
    valores = {campo: datos[campo] for campo in CAMPOS_DIRECCION if campo in datos}
    if valores.get("es_principal"):
        _desmarcar_principal(usuario_id)
    return Direccion.objects.create(usuario_id=usuario_id, **valores)


@transaction.atomic
def actualizar_direccion(usuario_id, direccion_id, datos):
    _bloquear_usuario(usuario_id)
    direccion = _direccion_del_usuario(usuario_id, direccion_id)
    campos = [campo for campo in CAMPOS_DIRECCION if campo in datos]
    if datos.get("es_principal"):
        _desmarcar_principal(usuario_id, excepto_id=direccion.pk)
    for campo in campos:
        setattr(direccion, campo, datos[campo])
    if campos:
        direccion.save(update_fields=campos)
    return direccion


@transaction.atomic
def eliminar_direccion(usuario_id, direccion_id):
    _bloquear_usuario(usuario_id)
    _direccion_del_usuario(usuario_id, direccion_id).delete()


def marcar_direccion_principal(usuario_id, direccion_id):
    return actualizar_direccion(usuario_id, direccion_id, {"es_principal": True})
