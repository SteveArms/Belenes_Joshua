"""Interfaz pública del módulo contacto."""

import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models import Count, Q

from apps.auditoria import services as auditoria
from apps.contacto.excepciones import DatosMensajeInvalidos, EstadoInvalido
from apps.contacto.models import AsuntoMensaje, EstadoMensaje, MensajeContacto

logger = logging.getLogger(__name__)

CAMPOS_PUBLICOS = ("nombre", "email", "telefono", "asunto", "mensaje")
ESTADOS = EstadoMensaje.choices
ASUNTOS = AsuntoMensaje.choices


def _limpiar(valor):
    return valor.strip() if isinstance(valor, str) else valor


def crear_mensaje(datos, usuario_id=None, ip=None):
    mensaje = MensajeContacto(
        **{campo: _limpiar(datos.get(campo, "")) for campo in CAMPOS_PUBLICOS},
        usuario_id=usuario_id,
        ip=ip,
    )
    try:
        mensaje.full_clean()
    except ValidationError as error:
        raise DatosMensajeInvalidos(error.message_dict) from error
    mensaje.save()
    transaction.on_commit(lambda: _avisar_por_correo(mensaje))
    return mensaje


def _avisar_por_correo(mensaje):
    destinatarios = settings.EMAIL_AVISOS_CONTACTO
    if not settings.EMAIL_HOST or not destinatarios:
        return
    cuerpo = (
        f"Nombre: {mensaje.nombre}\n"
        f"Email: {mensaje.email}\n"
        f"Teléfono: {mensaje.telefono or '—'}\n"
        f"Asunto: {mensaje.get_asunto_display()}\n\n"
        f"{mensaje.mensaje}\n"
    )
    correo = EmailMessage(
        subject=f"Nuevo mensaje de contacto: {mensaje.get_asunto_display()}",
        body=cuerpo,
        to=destinatarios,
        reply_to=[mensaje.email],
    )
    try:
        correo.send()
    except Exception:
        logger.exception("No se pudo enviar el aviso del mensaje de contacto %s.", mensaje.pk)


@transaction.atomic
def cambiar_estado(mensaje, estado, usuario_id, nota=None, ip=None):
    if estado not in EstadoMensaje.values:
        raise EstadoInvalido(estado)
    mensaje = MensajeContacto.objects.select_for_update().get(pk=mensaje.pk)
    anterior = mensaje.estado
    mensaje.estado = estado
    mensaje.atendido_por_id = usuario_id
    campos = ["estado", "atendido_por_id", "fecha_actualizacion"]
    if nota is not None:
        mensaje.nota_interna = nota.strip()
        campos.append("nota_interna")
    mensaje.save(update_fields=campos)
    auditoria.registrar(
        auditoria.Accion.CAMBIAR_ESTADO,
        "contacto",
        usuario_id=usuario_id,
        objeto_tipo="mensaje_contacto",
        objeto_id=mensaje.pk,
        descripcion=f"Mensaje de contacto {mensaje.pk}: {anterior} → {estado}",
        datos_antes={"estado": anterior},
        datos_despues={"estado": estado, "nota_interna": mensaje.nota_interna},
        ip=ip,
    )
    return mensaje


def _filtrar(mensajes, asunto=None, busqueda=""):
    if asunto:
        mensajes = mensajes.filter(asunto=asunto)
    busqueda = (busqueda or "").strip()
    if busqueda:
        mensajes = mensajes.filter(Q(nombre__icontains=busqueda) | Q(email__icontains=busqueda))
    return mensajes


def listar_mensajes(filtros=None):
    filtros = filtros or {}
    mensajes = _filtrar(
        MensajeContacto.objects.all(), filtros.get("asunto"), filtros.get("busqueda")
    )
    if filtros.get("estado"):
        mensajes = mensajes.filter(estado=filtros["estado"])
    return mensajes


def contar_por_estado(filtros=None):
    """Mensajes por estado (y en total) con el mismo asunto y búsqueda del listado."""
    filtros = filtros or {}
    mensajes = _filtrar(
        MensajeContacto.objects.all(), filtros.get("asunto"), filtros.get("busqueda")
    )
    filas = mensajes.values_list("estado").annotate(n=Count("pk")).order_by()
    conteos = dict.fromkeys(EstadoMensaje.values, 0)
    conteos.update(dict(filas))
    return {"todos": sum(conteos.values()), **conteos}


def contar_nuevos():
    return MensajeContacto.objects.filter(estado=EstadoMensaje.NUEVO).count()


def obtener_mensaje(mensaje_id):
    return MensajeContacto.objects.filter(pk=mensaje_id).first()


@transaction.atomic
def abrir_mensaje(mensaje, usuario_id, ip=None):
    """Al abrirlo por primera vez, un mensaje nuevo pasa a "en atención"."""
    mensaje = MensajeContacto.objects.select_for_update().get(pk=mensaje.pk)
    if mensaje.estado != EstadoMensaje.NUEVO:
        return mensaje
    return cambiar_estado(mensaje, EstadoMensaje.EN_ATENCION, usuario_id, ip=ip)
