"""
Interfaz pública del módulo usuarios (Registro, login, perfiles y direcciones).

Otros módulos solo deben comunicarse con usuarios a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from dataclasses import dataclass

from django.contrib.auth import authenticate
from django.contrib.auth.models import Group, Permission, update_last_login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.auditoria import services as auditoria
from apps.usuarios import roles
from apps.usuarios.exceptions import (
    CredencialesInvalidas,
    DireccionNoEncontrada,
    PasswordActualIncorrecta,
    RolInvalido,
    SesionInvalida,
    UsuarioNoEncontrado,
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
class ClienteDatos:
    id: int
    nombre: str
    iniciales: str
    email: str
    telefono: str
    fecha_registro: object


@dataclass(frozen=True)
class AccesoPersonal:
    es_personal: bool
    roles: tuple
    capacidades: tuple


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


def obtener_emails_por_ids(usuario_ids):
    """Devuelve {usuario_id: email}; los ids inexistentes no aparecen."""
    return dict(Usuario.objects.filter(pk__in=list(usuario_ids)).values_list("pk", "email"))


def obtener_direccion(usuario_id, direccion_id):
    """Devuelve DireccionDatos o None si no existe o pertenece a otro usuario."""
    return _direccion_a_datos(
        Direccion.objects.filter(pk=direccion_id, usuario_id=usuario_id).first()
    )


def _direccion_a_datos(direccion):
    if direccion is None:
        return None
    return DireccionDatos(
        id=direccion.pk,
        usuario_id=direccion.usuario_id,
        **{campo: getattr(direccion, campo) for campo in CAMPOS_DIRECCION},
    )


# Roles y capacidades del panel

CATALOGO_VER = "catalogo.ver"
CATALOGO_GESTIONAR = "catalogo.gestionar"
INVENTARIO_VER = "inventario.ver"
INVENTARIO_GESTIONAR = "inventario.gestionar"
PEDIDOS_GESTIONAR = "pedidos.gestionar"
CLIENTES_VER = "clientes.ver"
CONTACTO_GESTIONAR = "contacto.gestionar"
CAPACIDADES = (
    CATALOGO_VER,
    CATALOGO_GESTIONAR,
    INVENTARIO_VER,
    INVENTARIO_GESTIONAR,
    PEDIDOS_GESTIONAR,
    CLIENTES_VER,
    CONTACTO_GESTIONAR,
)

CAPACIDADES_POR_ROL = {
    roles.ADMINISTRADOR: CAPACIDADES,
    # Cada encargado ve la sección del otro sin poder modificarla.
    roles.ENCARGADO_CATALOGO: (CATALOGO_VER, CATALOGO_GESTIONAR, INVENTARIO_VER),
    roles.ENCARGADO_INVENTARIO: (CATALOGO_VER, INVENTARIO_VER, INVENTARIO_GESTIONAR),
    roles.ENCARGADO_PEDIDOS: (PEDIDOS_GESTIONAR, CONTACTO_GESTIONAR),
}
ALIAS_POR_ROL = {nombre: alias for alias, nombre in roles.ALIAS.items()}
SIN_ACCESO = AccesoPersonal(es_personal=False, roles=(), capacidades=())


def obtener_acceso(usuario):
    """Roles (por su alias) y capacidades del panel; un cliente no tiene ninguno."""
    if not (usuario and usuario.is_authenticated and usuario.is_active and usuario.is_staff):
        return SIN_ACCESO
    nombres = set(
        usuario.groups.filter(name__in=CAPACIDADES_POR_ROL).values_list("name", flat=True)
    )
    if not nombres:
        return SIN_ACCESO
    otorgadas = {c for nombre in nombres for c in CAPACIDADES_POR_ROL[nombre]}
    return AccesoPersonal(
        es_personal=True,
        roles=tuple(ALIAS_POR_ROL[nombre] for nombre in CAPACIDADES_POR_ROL if nombre in nombres),
        capacidades=tuple(c for c in CAPACIDADES if c in otorgadas),
    )


def tiene_capacidad(usuario, capacidad):
    return capacidad in obtener_acceso(usuario).capacidades


# Clientes (lectura para el panel)


def _iniciales(usuario):
    partes = [usuario.first_name.strip(), usuario.last_name.strip()]
    letras = "".join(parte[0] for parte in partes if parte)
    return (letras or usuario.email[:1]).upper()


def _cliente_a_datos(usuario):
    return ClienteDatos(
        id=usuario.pk,
        nombre=usuario.get_full_name() or usuario.email,
        iniciales=_iniciales(usuario),
        email=usuario.email,
        telefono=usuario.telefono,
        fecha_registro=usuario.fecha_creacion,
    )


def _clientes():
    return Usuario.objects.filter(is_staff=False, is_superuser=False)


def filtrar_clientes(busqueda=""):
    """Queryset para paginar; se convierte con detallar_clientes."""
    clientes = _clientes()
    texto = (busqueda or "").strip()
    if texto:
        filtro = Q(email__icontains=texto) | Q(telefono__icontains=texto)
        for palabra in texto.split():
            filtro |= Q(first_name__icontains=palabra) | Q(last_name__icontains=palabra)
        clientes = clientes.filter(filtro)
    return clientes.order_by("-fecha_creacion", "-id")


def detallar_clientes(clientes):
    return [_cliente_a_datos(usuario) for usuario in clientes]


def obtener_cliente(usuario_id):
    """ClienteDatos de un cliente (no personal) o None."""
    usuario = _clientes().filter(pk=usuario_id).first()
    return _cliente_a_datos(usuario) if usuario else None


def contar_clientes():
    return _clientes().count()


def enlace_whatsapp(telefono):
    """Chat de WhatsApp con un celular peruano; None si el número no es válido."""
    digitos = "".join(c for c in telefono or "" if c.isdigit())
    if len(digitos) == 11 and digitos.startswith("51"):
        digitos = digitos[2:]
    if len(digitos) != 9 or not digitos.startswith("9"):
        return None
    return f"https://wa.me/51{digitos}"


def obtener_direccion_principal(usuario_id):
    """La marcada como principal o, si no hay, la más antigua."""
    return _direccion_a_datos(
        listar_direcciones(usuario_id).order_by("-es_principal", "id").first()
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


def registrar_inicio_sesion(usuario, ip=None):
    if not usuario.is_staff:
        return None
    return auditoria.registrar(
        auditoria.Accion.INICIO_SESION,
        "usuarios",
        usuario_id=usuario.pk,
        objeto_tipo="usuario",
        objeto_id=usuario.pk,
        descripcion=f"Inicio de sesión de {usuario.email}",
        ip=ip,
    )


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
    pendientes = OutstandingToken.objects.filter(user_id=usuario_id, blacklistedtoken__isnull=True)
    BlacklistedToken.objects.bulk_create(
        [BlacklistedToken(token=token) for token in pendientes], ignore_conflicts=True
    )


# Registro, perfil y contraseña


def _validar_password(password, usuario, campo):
    try:
        validate_password(password, user=usuario)
    except DjangoValidationError as error:
        raise ValidationError({campo: list(error.messages)}) from error


def registrar_usuario(email, password, first_name, last_name, telefono=""):
    email = normalizar_email(email)
    if Usuario.objects.filter(email__iexact=email).exists():
        raise ValidationError({"email": [EMAIL_EN_USO]})

    usuario = Usuario(email=email, first_name=first_name, last_name=last_name, telefono=telefono)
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


@transaction.atomic
def asignar_rol(email, rol):
    """Deja al usuario con un solo rol de la tienda y lo marca como staff."""
    nombre_rol = roles.resolver_rol(rol)
    if nombre_rol is None:
        disponibles = ", ".join(f"{alias} ({nombre})" for alias, nombre in roles.ALIAS.items())
        raise RolInvalido(f"El rol '{rol}' no existe. Roles disponibles: {disponibles}.")
    usuario = Usuario.objects.filter(email=normalizar_email(email)).first()
    if usuario is None:
        raise UsuarioNoEncontrado(f"No existe un usuario con el email {email}.")

    roles.sincronizar_roles(Group, Permission)
    usuario.groups.remove(*Group.objects.filter(name__in=roles.PERMISOS))
    usuario.groups.add(Group.objects.get(name=nombre_rol))
    usuario.is_staff = True
    usuario.save(update_fields=["is_staff"])
    return nombre_rol
