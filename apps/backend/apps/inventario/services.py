"""
Interfaz pública del módulo inventario (Stock y disponibilidad).

Otros módulos solo deben comunicarse con inventario a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.catalogo import services as catalogo
from apps.inventario.excepciones import (
    CantidadInvalida,
    ReservaInvalida,
    StockInsuficiente,
    VarianteNoExiste,
)
from apps.inventario.models import (
    EstadoReserva,
    EstadoStock,
    MovimientoInventario,
    ReservaStock,
    Stock,
    TipoMovimiento,
)

MINUTOS_RESERVA = 15
# Tope público de unidades por compra: evita revelar el stock exacto.
TOPE_CANTIDAD_MAXIMA = 10

DISPONIBLE = "disponible"
POCAS_UNIDADES = "pocas_unidades"
AGOTADO = "agotado"


@dataclass(frozen=True)
class StockDatos:
    variante_id: int
    disponible: int
    reservada: int
    vendible: int


@dataclass(frozen=True)
class DisponibilidadVariante:
    variante_id: int
    estado: str
    cantidad_maxima: int


@dataclass(frozen=True)
class StockAdminDatos:
    variante_id: int
    producto: str | None
    variante: str | None
    sku: str | None
    disponible: int
    reservada: int
    vendible: int
    umbral_stock_bajo: int
    estado: str
    fecha_actualizacion: object


@dataclass(frozen=True)
class FaltanteStock:
    variante_id: int
    pedido: int
    disponible: int


def _a_datos(stock):
    return StockDatos(
        variante_id=stock.variante_id,
        disponible=stock.cantidad_disponible,
        reservada=stock.cantidad_reservada,
        vendible=stock.cantidad_vendible,
    )


def _validar_cantidad(cantidad, minimo=1):
    if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad < minimo:
        raise CantidadInvalida(f"La cantidad debe ser un entero mayor o igual que {minimo}.")


def _agrupar(items):
    """Suma las cantidades por variante y las ordena por variante_id."""
    totales = defaultdict(int)
    for variante_id, cantidad in items:
        _validar_cantidad(cantidad)
        totales[variante_id] += cantidad
    return dict(sorted(totales.items()))


def _bloquear(variante_ids):
    # Siempre en orden de variante_id para que dos transacciones no se bloqueen mutuamente.
    filas = Stock.objects.select_for_update().filter(variante_id__in=variante_ids)
    return {stock.variante_id: stock for stock in filas.order_by("variante_id")}


def _bloquear_o_crear(variante_id):
    if not catalogo.obtener_variantes_por_ids([variante_id]):
        raise VarianteNoExiste(variante_id)
    Stock.objects.get_or_create(variante_id=variante_id)
    return _bloquear([variante_id])[variante_id]


def _registrar(stock, tipo, cantidad, motivo="", referencia="", usuario_id=None):
    MovimientoInventario.objects.create(
        variante_id=stock.variante_id,
        tipo=tipo,
        cantidad=cantidad,
        stock_resultante=stock.cantidad_disponible,
        motivo=motivo,
        referencia=referencia,
        usuario_id=usuario_id,
    )


def _guardar(stock):
    stock.save(update_fields=["cantidad_disponible", "cantidad_reservada", "fecha_actualizacion"])


def _comprobar_suficiente(totales, stocks):
    for variante_id, cantidad in totales.items():
        stock = stocks.get(variante_id)
        vendible = stock.cantidad_vendible if stock else 0
        if vendible < cantidad:
            raise StockInsuficiente(variante_id, cantidad, vendible)


# Consultas


def obtener_stock(variante_id):
    return obtener_stock_multiple([variante_id])[variante_id]


def obtener_stock_multiple(variante_ids):
    vendibles = dict.fromkeys(variante_ids, 0)
    filas = Stock.objects.filter(variante_id__in=list(vendibles)).values_list(
        "variante_id", "cantidad_disponible", "cantidad_reservada"
    )
    for variante_id, disponible, reservada in filas:
        vendibles[variante_id] = disponible - reservada
    return vendibles


def obtener_disponibilidad_productos(producto_ids):
    variantes = catalogo.obtener_ids_variantes_activas(producto_ids)
    vendibles = obtener_stock_multiple([v for ids in variantes.values() for v in ids])
    return {
        producto_id: any(vendibles[variante_id] > 0 for variante_id in ids)
        for producto_id, ids in variantes.items()
    }


def obtener_disponibilidad_variantes(variante_ids):
    filas = {
        variante_id: (disponible - reservada, umbral)
        for variante_id, disponible, reservada, umbral in Stock.objects.filter(
            variante_id__in=list(variante_ids)
        ).values_list(
            "variante_id", "cantidad_disponible", "cantidad_reservada", "umbral_stock_bajo"
        )
    }
    resultado = []
    for variante_id in variante_ids:
        vendible, umbral = filas.get(variante_id, (0, 0))
        if vendible <= 0:
            estado = AGOTADO
        elif vendible <= umbral:
            estado = POCAS_UNIDADES
        else:
            estado = DISPONIBLE
        resultado.append(
            DisponibilidadVariante(variante_id, estado, max(0, min(vendible, TOPE_CANTIDAD_MAXIMA)))
        )
    return resultado


def filtrar_stock(estado=None):
    stocks = Stock.objects.annotate(
        vendible=F("cantidad_disponible") - F("cantidad_reservada")
    ).order_by("variante_id")
    if estado == EstadoStock.AGOTADO:
        return stocks.filter(vendible__lte=0)
    if estado == EstadoStock.STOCK_BAJO:
        return stocks.filter(vendible__gt=0, vendible__lte=F("umbral_stock_bajo"))
    if estado == EstadoStock.OK:
        return stocks.filter(vendible__gt=F("umbral_stock_bajo"))
    return stocks


def detallar_stock(stocks):
    stocks = list(stocks)
    variantes = catalogo.obtener_variantes_por_ids(s.variante_id for s in stocks)
    resultado = []
    for stock in stocks:
        variante = variantes.get(stock.variante_id)
        resultado.append(
            StockAdminDatos(
                variante_id=stock.variante_id,
                producto=variante.producto_nombre if variante else None,
                variante=variante.nombre if variante else None,
                sku=variante.sku if variante else None,
                disponible=stock.cantidad_disponible,
                reservada=stock.cantidad_reservada,
                vendible=stock.cantidad_vendible,
                umbral_stock_bajo=stock.umbral_stock_bajo,
                estado=stock.estado,
                fecha_actualizacion=stock.fecha_actualizacion,
            )
        )
    return resultado


def filtrar_movimientos(variante_id=None, tipo=None, desde=None, hasta=None):
    movimientos = MovimientoInventario.objects.all()
    if variante_id is not None:
        movimientos = movimientos.filter(variante_id=variante_id)
    if tipo:
        movimientos = movimientos.filter(tipo=tipo)
    if desde:
        movimientos = movimientos.filter(fecha__date__gte=desde)
    if hasta:
        movimientos = movimientos.filter(fecha__date__lte=hasta)
    return movimientos.order_by("-fecha", "-id")


def verificar_stock(items):
    totales = _agrupar(items)
    vendibles = obtener_stock_multiple(list(totales))
    return [
        FaltanteStock(variante_id, cantidad, vendibles[variante_id])
        for variante_id, cantidad in totales.items()
        if vendibles[variante_id] < cantidad
    ]


# Operaciones


@transaction.atomic
def registrar_entrada(variante_id, cantidad, motivo, usuario_id=None):
    _validar_cantidad(cantidad)
    stock = _bloquear_o_crear(variante_id)
    stock.cantidad_disponible += cantidad
    _guardar(stock)
    _registrar(stock, TipoMovimiento.ENTRADA, cantidad, motivo, usuario_id=usuario_id)
    return _a_datos(stock)


@transaction.atomic
def ajustar_stock(variante_id, nueva_cantidad, motivo, usuario_id=None):
    _validar_cantidad(nueva_cantidad, minimo=0)
    stock = _bloquear_o_crear(variante_id)
    if nueva_cantidad < stock.cantidad_reservada:
        raise CantidadInvalida(
            f"La cantidad no puede ser menor que lo reservado ({stock.cantidad_reservada})."
        )
    diferencia = nueva_cantidad - stock.cantidad_disponible
    if diferencia:
        stock.cantidad_disponible = nueva_cantidad
        _guardar(stock)
        tipo = TipoMovimiento.AJUSTE_POSITIVO if diferencia > 0 else TipoMovimiento.AJUSTE_NEGATIVO
        _registrar(stock, tipo, abs(diferencia), motivo, usuario_id=usuario_id)
    return _a_datos(stock)


@transaction.atomic
def descontar_stock(items, referencia):
    totales = _agrupar(items)
    stocks = _bloquear(list(totales))
    _comprobar_suficiente(totales, stocks)
    for variante_id, cantidad in totales.items():
        stock = stocks[variante_id]
        stock.cantidad_disponible -= cantidad
        _guardar(stock)
        _registrar(stock, TipoMovimiento.VENTA, cantidad, referencia=referencia)
    return [_a_datos(stocks[variante_id]) for variante_id in totales]


@transaction.atomic
def devolver_stock(items, referencia):
    totales = _agrupar(items)
    resultado = []
    for variante_id, cantidad in totales.items():
        stock = _bloquear_o_crear(variante_id)
        stock.cantidad_disponible += cantidad
        _guardar(stock)
        _registrar(stock, TipoMovimiento.DEVOLUCION, cantidad, referencia=referencia)
        resultado.append(_a_datos(stock))
    return resultado


@transaction.atomic
def reservar_stock(items, referencia, minutos=MINUTOS_RESERVA):
    totales = _agrupar(items)
    if ReservaStock.objects.filter(referencia=referencia, estado=EstadoReserva.ACTIVA).exists():
        raise ReservaInvalida(f"Ya hay una reserva activa para '{referencia}'.")
    stocks = _bloquear(list(totales))
    _comprobar_suficiente(totales, stocks)
    expira_en = timezone.now() + timedelta(minutes=minutos)
    for variante_id, cantidad in totales.items():
        stock = stocks[variante_id]
        stock.cantidad_reservada += cantidad
        _guardar(stock)
        ReservaStock.objects.create(
            variante_id=variante_id, cantidad=cantidad, referencia=referencia, expira_en=expira_en
        )
        _registrar(stock, TipoMovimiento.RESERVA, cantidad, referencia=referencia)
    return expira_en


def _reservas_activas(referencia):
    reservas = list(
        ReservaStock.objects.select_for_update()
        .filter(referencia=referencia, estado=EstadoReserva.ACTIVA)
        .order_by("variante_id")
    )
    if not reservas:
        raise ReservaInvalida(f"No hay una reserva activa para '{referencia}'.")
    return reservas


def _cerrar_reservas(reservas, estado, tipo, motivo=""):
    stocks = _bloquear([reserva.variante_id for reserva in reservas])
    for reserva in reservas:
        stock = stocks[reserva.variante_id]
        stock.cantidad_reservada -= reserva.cantidad
        if estado == EstadoReserva.CONFIRMADA:
            stock.cantidad_disponible -= reserva.cantidad
        _guardar(stock)
        reserva.estado = estado
        reserva.save(update_fields=["estado"])
        _registrar(stock, tipo, reserva.cantidad, motivo, referencia=reserva.referencia)


@transaction.atomic
def confirmar_reserva(referencia):
    reservas = _reservas_activas(referencia)
    if any(reserva.expira_en <= timezone.now() for reserva in reservas):
        raise ReservaInvalida(f"La reserva '{referencia}' venció.")
    _cerrar_reservas(reservas, EstadoReserva.CONFIRMADA, TipoMovimiento.VENTA)


@transaction.atomic
def liberar_reserva(referencia):
    _cerrar_reservas(
        _reservas_activas(referencia),
        EstadoReserva.LIBERADA,
        TipoMovimiento.LIBERACION_RESERVA,
    )


@transaction.atomic
def liberar_reservas_vencidas():
    vencidas = list(
        ReservaStock.objects.select_for_update(skip_locked=True)
        .filter(estado=EstadoReserva.ACTIVA, expira_en__lte=timezone.now())
        .order_by("variante_id")
    )
    if vencidas:
        _cerrar_reservas(
            vencidas,
            EstadoReserva.VENCIDA,
            TipoMovimiento.LIBERACION_RESERVA,
            motivo="Reserva vencida",
        )
    return len(vencidas)
