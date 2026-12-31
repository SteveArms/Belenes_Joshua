"""Interfaz pública del módulo contenido."""

from dataclasses import dataclass

from django.db import transaction

from apps.auditoria import services as auditoria
from apps.contenido.datos_iniciales import ELEMENTOS, IMAGEN_BASE, IMAGEN_PORTADA, PAGINA
from apps.contenido.models import (
    ETIQUETA_FRONTEND_NOSOTROS,
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PaginaNosotros,
    PasoProceso,
    UbicacionCifra,
    ValorMarca,
)
from apps.core import revalidacion
from apps.core.services import obtener_imagenes_base

MODULO = "contenido"
CAMPOS_SIN_AUDITAR = {"id", "fecha_actualizacion"}


@dataclass(frozen=True)
class ContenidoPagina:
    pagina: PaginaNosotros
    valores: list[ValorMarca]
    pasos: list[PasoProceso]
    materiales: list[MaterialTecnica]
    cifras: dict[str, list[Cifra]]
    equipo: list[MiembroEquipo]


def obtener_pagina_nosotros():
    """Contenido activo y ordenado, o None si la página aún no tiene contenido."""
    pagina = PaginaNosotros.objects.exclude(titulo="").first()
    if pagina is None:
        return None
    cifras = {ubicacion: [] for ubicacion in UbicacionCifra.values}
    for cifra in _activos(Cifra):
        cifras[cifra.ubicacion].append(cifra)
    return ContenidoPagina(
        pagina=pagina,
        valores=_activos(ValorMarca),
        pasos=_activos(PasoProceso),
        materiales=_activos(MaterialTecnica),
        cifras=cifras,
        equipo=_activos(MiembroEquipo),
    )


def _activos(modelo):
    return list(modelo.objects.filter(activo=True))


def obtener_o_crear_pagina():
    pagina, _ = PaginaNosotros.objects.get_or_create(pk=1)
    return pagina


def _instantanea(objeto):
    datos = {}
    for campo in objeto._meta.concrete_fields:
        if campo.name in CAMPOS_SIN_AUDITAR:
            continue
        valor = getattr(objeto, campo.name)
        datos[campo.name] = getattr(valor, "public_id", valor)
    return datos


def _auditar(accion, objeto, objeto_id, usuario_id, ip, antes=None, despues=None):
    auditoria.registrar(
        accion,
        MODULO,
        usuario_id=usuario_id,
        objeto_tipo=objeto._meta.model_name,
        objeto_id=objeto_id,
        descripcion=f"{objeto._meta.verbose_name.capitalize()}: {objeto}",
        datos_antes=antes,
        datos_despues=despues,
        ip=ip,
    )


def _accion_de(cambios, despues):
    if cambios == {"activo"}:
        return auditoria.Accion.ACTIVAR if despues["activo"] else auditoria.Accion.DESACTIVAR
    if cambios == {"orden"}:
        return auditoria.Accion.REORDENAR
    return auditoria.Accion.ACTUALIZAR


@transaction.atomic
def guardar(objeto, usuario_id=None, ip=None):
    anterior = type(objeto).objects.filter(pk=objeto.pk).first() if objeto.pk else None
    objeto.save()
    despues = _instantanea(objeto)
    if anterior is None:
        _auditar(auditoria.Accion.CREAR, objeto, objeto.pk, usuario_id, ip, despues=despues)
        return objeto
    antes = _instantanea(anterior)
    cambios = {campo for campo in despues if antes[campo] != despues[campo]}
    if cambios:
        accion = _accion_de(cambios, despues)
        _auditar(accion, objeto, objeto.pk, usuario_id, ip, antes, despues)
    return objeto


@transaction.atomic
def eliminar(objeto, usuario_id=None, ip=None):
    objeto_id, antes = objeto.pk, _instantanea(objeto)
    objeto.delete()
    _auditar(auditoria.Accion.ELIMINAR, objeto, objeto_id, usuario_id, ip, antes=antes)


def _sin_imagen(fila):
    return {k: v for k, v in fila.items() if k not in ("imagen", "texto_alternativo")}


@transaction.atomic
def cargar_contenido_inicial():
    """Rellena solo lo que está vacío: nunca pisa ni duplica lo que ya se editó."""
    creados = {}
    hay_imagen = any(imagen["public_id"] == IMAGEN_BASE for imagen in obtener_imagenes_base())
    pagina = PaginaNosotros.objects.select_for_update().filter(pk=1).first()
    if pagina is None or not pagina.titulo:
        pagina = PaginaNosotros(**PAGINA, **(IMAGEN_PORTADA if hay_imagen else {}))
        pagina.full_clean(validate_unique=False, validate_constraints=False)
        pagina.save()
        creados["página"] = 1
    for modelo, filas in ELEMENTOS:
        if modelo.objects.exists():
            continue
        if not hay_imagen:
            filas = [_sin_imagen(fila) for fila in filas]
        objetos = [modelo(orden=orden, **fila) for orden, fila in enumerate(filas, start=1)]
        for objeto in objetos:
            objeto.full_clean()
        modelo.objects.bulk_create(objetos)
        creados[str(modelo._meta.verbose_name_plural)] = len(objetos)
    if creados:
        auditoria.registrar(
            auditoria.Accion.CREAR,
            MODULO,
            objeto_tipo=PaginaNosotros._meta.model_name,
            objeto_id=1,
            descripcion="Contenido inicial de la página Nosotros",
            datos_despues=creados,
        )
        revalidacion.revalidar_frontend(ETIQUETA_FRONTEND_NOSOTROS, esperar=True)
    return creados
