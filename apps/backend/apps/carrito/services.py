"""
Interfaz pública del módulo carrito (Carrito de compras).

Otros módulos solo deben comunicarse con carrito a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

import uuid
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import NamedTuple

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.carrito.excepciones import (
    CantidadInvalida,
    CarritoNoActivo,
    CarritoNoValido,
    CarritoVacio,
    ItemNoEncontrado,
    StockInsuficiente,
    VarianteNoDisponible,
)
from apps.carrito.models import CANTIDAD_MAXIMA, Carrito, EstadoCarrito, ItemCarrito
from apps.catalogo import services as catalogo
from apps.catalogo.services import ImagenDatos
from apps.inventario import services as inventario

DIAS_PARA_ABANDONAR = 30
DIAS_PARA_BORRAR = 60

PRECIO_CAMBIO = "precio_cambio"
STOCK_INSUFICIENTE = "stock_insuficiente"
SIN_STOCK = "sin_stock"
VARIANTE_NO_DISPONIBLE = "variante_no_disponible"
# Avisos que impiden pasar al checkout; el cambio de precio solo informa.
AVISOS_BLOQUEANTES = {STOCK_INSUFICIENTE, SIN_STOCK, VARIANTE_NO_DISPONIBLE}


@dataclass(frozen=True)
class ItemResumen:
    id: int
    variante_id: int
    producto_nombre: str
    producto_slug: str
    variante_nombre: str
    variante_slug: str
    imagen: ImagenDatos | None
    precio_actual: Decimal | None
    precio_al_agregar: Decimal
    cantidad: int
    subtotal: Decimal
    avisos: tuple[str, ...]
    cantidad_maxima: int

    @property
    def bloqueado(self):
        return bool(AVISOS_BLOQUEANTES.intersection(self.avisos))


@dataclass(frozen=True)
class ResumenCarrito:
    carrito_id: int | None
    items: tuple[ItemResumen, ...]
    total_unidades: int
    subtotal: Decimal
    puede_continuar: bool


class ItemParaPedido(NamedTuple):
    variante_id: int
    cantidad: int
    precio_actual: Decimal


@dataclass(frozen=True)
class ResultadoLimpieza:
    marcados_abandonados: int
    borrados: int


def _validar_cantidad(cantidad):
    if isinstance(cantidad, bool) or not isinstance(cantidad, int):
        raise CantidadInvalida(cantidad, CANTIDAD_MAXIMA)
    if not 1 <= cantidad <= CANTIDAD_MAXIMA:
        raise CantidadInvalida(cantidad, CANTIDAD_MAXIMA)


def _variante_disponible(variante_id):
    variante = catalogo.obtener_variante_por_id(variante_id)
    if variante is None:
        raise VarianteNoDisponible(variante_id)
    return variante


def _comprobar_stock(variante_id, cantidad):
    vendible = inventario.obtener_stock(variante_id)
    if cantidad > vendible:
        raise StockInsuficiente(variante_id, cantidad, max(vendible, 0))


def _bloquear(carrito):
    # Bloquea la fila del carrito para que dos peticiones no lo modifiquen a la vez.
    bloqueado = Carrito.objects.select_for_update().get(pk=carrito.pk)
    if bloqueado.estado != EstadoCarrito.ACTIVO:
        raise CarritoNoActivo(carrito.pk)
    return bloqueado


def _tocar(carrito):
    carrito.save(update_fields=["fecha_actualizacion"])


def _item_del_carrito(carrito, item_id):
    item = ItemCarrito.objects.filter(carrito=carrito, pk=item_id).first()
    if item is None:
        raise ItemNoEncontrado(item_id)
    return item


def _carrito_activo_de_usuario(usuario_id):
    return Carrito.objects.filter(usuario_id=usuario_id, estado=EstadoCarrito.ACTIVO).first()


def _crear_carrito_de_usuario(usuario_id):
    try:
        with transaction.atomic():
            return Carrito.objects.create(usuario_id=usuario_id)
    except IntegrityError:
        # Otra petición lo creó al mismo tiempo.
        return _carrito_activo_de_usuario(usuario_id)


def obtener_carrito(usuario_id=None, token_invitado=None):
    """Carrito para consultar, sin crear ni modificar nada; None si no hay.

    Del invitado también devuelve el abandonado: al volver a escribir se reactiva.
    """
    if usuario_id is not None:
        return _carrito_activo_de_usuario(usuario_id)
    if token_invitado is None:
        return None
    return Carrito.objects.filter(
        token_invitado=token_invitado,
        estado__in=[EstadoCarrito.ACTIVO, EstadoCarrito.ABANDONADO],
    ).first()


def obtener_o_crear_carrito(usuario_id=None, token_invitado=None):
    """Carrito activo del usuario o del invitado; si se da usuario_id, tiene prioridad.

    Un token desconocido o de un carrito convertido genera un carrito nuevo con otro
    token: el cliente debe guardar el token_invitado del carrito devuelto.
    """
    if usuario_id is not None:
        return _carrito_activo_de_usuario(usuario_id) or _crear_carrito_de_usuario(usuario_id)

    if token_invitado is not None:
        carrito = Carrito.objects.filter(token_invitado=token_invitado).first()
        if carrito and carrito.estado == EstadoCarrito.ABANDONADO:
            carrito.estado = EstadoCarrito.ACTIVO
            carrito.save(update_fields=["estado", "fecha_actualizacion"])
        if carrito and carrito.estado == EstadoCarrito.ACTIVO:
            return carrito

    return Carrito.objects.create(token_invitado=uuid.uuid4())


def agregar_item(carrito, variante_id, cantidad):
    _validar_cantidad(cantidad)
    variante = _variante_disponible(variante_id)
    with transaction.atomic():
        carrito = _bloquear(carrito)
        item = ItemCarrito.objects.filter(carrito=carrito, variante_id=variante_id).first()
        nueva = cantidad + (item.cantidad if item else 0)
        if nueva > CANTIDAD_MAXIMA:
            raise CantidadInvalida(nueva, CANTIDAD_MAXIMA)
        _comprobar_stock(variante_id, nueva)
        if item is None:
            item = ItemCarrito(carrito=carrito, variante_id=variante_id)
        item.cantidad = nueva
        item.precio_al_agregar = variante.precio
        item.save()
        _tocar(carrito)
    return item


def actualizar_cantidad(carrito, item_id, cantidad):
    _validar_cantidad(cantidad)
    with transaction.atomic():
        carrito = _bloquear(carrito)
        item = _item_del_carrito(carrito, item_id)
        _variante_disponible(item.variante_id)
        _comprobar_stock(item.variante_id, cantidad)
        item.cantidad = cantidad
        item.save(update_fields=["cantidad"])
        _tocar(carrito)
    return item


def eliminar_item(carrito, item_id):
    with transaction.atomic():
        carrito = _bloquear(carrito)
        _item_del_carrito(carrito, item_id).delete()
        _tocar(carrito)


def vaciar_carrito(carrito):
    with transaction.atomic():
        carrito = _bloquear(carrito)
        carrito.items.all().delete()
        _tocar(carrito)


def _resumir_item(item, variante, disponible, vendible, imagenes):
    if variante is None or not disponible:
        return ItemResumen(
            id=item.pk,
            variante_id=item.variante_id,
            producto_nombre=variante.producto_nombre if variante else "",
            producto_slug=variante.producto_slug if variante else "",
            variante_nombre=variante.nombre if variante else "",
            variante_slug=variante.slug if variante else "",
            imagen=imagenes.get(variante.producto_id) if variante else None,
            precio_actual=None,
            precio_al_agregar=item.precio_al_agregar,
            cantidad=item.cantidad,
            subtotal=Decimal("0.00"),
            avisos=(VARIANTE_NO_DISPONIBLE,),
            cantidad_maxima=0,
        )

    avisos = []
    if variante.precio != item.precio_al_agregar:
        avisos.append(PRECIO_CAMBIO)
    if vendible <= 0:
        avisos.append(SIN_STOCK)
    elif item.cantidad > vendible:
        avisos.append(STOCK_INSUFICIENTE)
    return ItemResumen(
        id=item.pk,
        variante_id=item.variante_id,
        producto_nombre=variante.producto_nombre,
        producto_slug=variante.producto_slug,
        variante_nombre=variante.nombre,
        variante_slug=variante.slug,
        imagen=imagenes.get(variante.producto_id),
        precio_actual=variante.precio,
        precio_al_agregar=item.precio_al_agregar,
        cantidad=item.cantidad,
        subtotal=variante.precio * item.cantidad,
        avisos=tuple(avisos),
        cantidad_maxima=max(min(CANTIDAD_MAXIMA, vendible), 0),
    )


def obtener_resumen(carrito):
    """Resumen para mostrar el carrito con un número fijo de consultas.

    Con carrito=None devuelve un carrito vacío. Los totales solo cuentan los ítems
    cuya variante sigue a la venta.
    """
    items = list(carrito.items.all()) if carrito else []
    ids = [item.variante_id for item in items]
    variantes = catalogo.obtener_variantes_por_ids(ids) if ids else {}
    disponibles = catalogo.obtener_ids_variantes_disponibles(ids) if ids else set()
    imagenes = (
        catalogo.obtener_imagenes_principales({v.producto_id for v in variantes.values()})
        if variantes
        else {}
    )
    vendibles = inventario.obtener_stock_multiple(ids) if ids else {}

    resumidos = tuple(
        _resumir_item(
            item,
            variantes.get(item.variante_id),
            item.variante_id in disponibles,
            vendibles.get(item.variante_id, 0),
            imagenes,
        )
        for item in items
    )
    a_la_venta = [item for item in resumidos if item.precio_actual is not None]
    return ResumenCarrito(
        carrito_id=carrito.pk if carrito else None,
        items=resumidos,
        total_unidades=sum(item.cantidad for item in a_la_venta),
        subtotal=sum((item.subtotal for item in a_la_venta), Decimal("0.00")),
        puede_continuar=not any(item.bloqueado for item in resumidos),
    )


def fusionar_carritos(token_invitado, usuario_id):
    """Pasa los ítems del carrito de invitado al del usuario y borra el de invitado.

    Las cantidades sumadas se recortan a 10 y al stock disponible, pero nunca quedan
    por debajo de lo que el usuario ya tenía; el resumen avisará si falta stock.
    """
    with transaction.atomic():
        invitado = (
            Carrito.objects.select_for_update()
            .filter(
                token_invitado=token_invitado,
                estado__in=[EstadoCarrito.ACTIVO, EstadoCarrito.ABANDONADO],
            )
            .first()
        )
        carrito = _bloquear(obtener_o_crear_carrito(usuario_id=usuario_id))
        if invitado is None:
            return carrito

        items_invitado = list(invitado.items.all())
        propios = {
            item.variante_id: item
            for item in carrito.items.filter(
                variante_id__in=[item.variante_id for item in items_invitado]
            )
        }
        vendibles = inventario.obtener_stock_multiple([i.variante_id for i in items_invitado])

        for item in items_invitado:
            propio = propios.get(item.variante_id)
            tenia = propio.cantidad if propio else 0
            limite = min(CANTIDAD_MAXIMA, vendibles.get(item.variante_id, 0))
            cantidad = max(min(tenia + item.cantidad, limite), tenia, 1)
            if propio:
                propio.cantidad = min(cantidad, CANTIDAD_MAXIMA)
                propio.save(update_fields=["cantidad"])
            else:
                ItemCarrito.objects.create(
                    carrito=carrito,
                    variante_id=item.variante_id,
                    cantidad=min(cantidad, CANTIDAD_MAXIMA),
                    precio_al_agregar=item.precio_al_agregar,
                )

        invitado.delete()
        _tocar(carrito)
    return carrito


def obtener_carrito_para_checkout(usuario_id=None, token_invitado=None):
    """Carrito con el que se hace el pedido; el de invitado se fusiona si hay sesión."""
    if usuario_id is not None:
        if token_invitado is not None:
            return fusionar_carritos(token_invitado, usuario_id)
        return _carrito_activo_de_usuario(usuario_id)
    carrito = obtener_carrito(token_invitado=token_invitado)
    if carrito and carrito.estado == EstadoCarrito.ABANDONADO:
        carrito = obtener_o_crear_carrito(token_invitado=token_invitado)
    return carrito


def validar_para_checkout(carrito):
    """Ítems listos para crear el pedido o CarritoNoValido con los problemas."""
    if carrito is None:
        raise CarritoVacio()
    if carrito.estado != EstadoCarrito.ACTIVO:
        raise CarritoNoActivo(carrito.pk)
    resumen = obtener_resumen(carrito)
    if not resumen.items:
        raise CarritoVacio()

    problemas = [
        {
            "item_id": item.id,
            "variante_id": item.variante_id,
            "avisos": list(item.avisos),
            "cantidad_maxima": item.cantidad_maxima,
        }
        for item in resumen.items
        if item.bloqueado
    ]
    if problemas:
        raise CarritoNoValido(problemas)
    return [
        ItemParaPedido(item.variante_id, item.cantidad, item.precio_actual)
        for item in resumen.items
    ]


def marcar_como_convertido(carrito_id):
    with transaction.atomic():
        carrito = Carrito.objects.select_for_update().filter(pk=carrito_id).first()
        if carrito is None or carrito.estado != EstadoCarrito.ACTIVO:
            raise CarritoNoActivo(carrito_id)
        carrito.estado = EstadoCarrito.CONVERTIDO
        carrito.save(update_fields=["estado", "fecha_actualizacion"])


def limpiar_carritos_abandonados(simular=False, ahora=None):
    """Marca como abandonados los carritos de invitado sin actividad en 30 días y borra
    los que llevan más de 60. Con simular=True solo cuenta, sin cambiar nada."""
    ahora = ahora or timezone.now()
    de_invitado = Carrito.objects.filter(usuario_id__isnull=True).exclude(
        estado=EstadoCarrito.CONVERTIDO
    )
    a_borrar = de_invitado.filter(fecha_actualizacion__lt=ahora - timedelta(DIAS_PARA_BORRAR))
    a_abandonar = de_invitado.filter(
        estado=EstadoCarrito.ACTIVO,
        fecha_actualizacion__lt=ahora - timedelta(DIAS_PARA_ABANDONAR),
        fecha_actualizacion__gte=ahora - timedelta(DIAS_PARA_BORRAR),
    )
    if simular:
        return ResultadoLimpieza(a_abandonar.count(), a_borrar.count())

    with transaction.atomic():
        _, borrados = a_borrar.delete()
        # update() no toca fecha_actualizacion: el plazo de borrado sigue contando.
        marcados = a_abandonar.update(estado=EstadoCarrito.ABANDONADO)
    return ResultadoLimpieza(marcados, borrados.get(Carrito._meta.label, 0))
