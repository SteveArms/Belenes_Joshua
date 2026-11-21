"""
Interfaz pública del módulo inventario (Stock y disponibilidad).

Otros módulos solo deben comunicarse con inventario a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, F, Q
from django.utils import timezone

from apps.auditoria import services as auditoria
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
class StockPanelDatos:
    variante_id: int
    producto: str | None
    tamano: str | None
    sku: str | None
    imagen_url: str | None
    disponible: int
    reservado: int
    vendible: int
    umbral_stock_bajo: int
    estado: str


@dataclass(frozen=True)
class MovimientoPanelDatos:
    id: int
    fecha: object
    variante_id: int
    producto: str | None
    tamano: str | None
    tipo: str
    tipo_nombre: str
    cantidad: int
    stock_resultante: int
    motivo: str
    referencia: str
    usuario_id: int | None


@dataclass(frozen=True)
class ResumenInventario:
    total_variantes: int
    agotados: int
    stock_bajo: int


@dataclass(frozen=True)
class ResumenStockVariante:
    vendible: int
    estado: str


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


def obtener_resumen_stock(variante_ids):
    """{variante_id: ResumenStockVariante} en una sola consulta; sin fila de stock, agotada."""
    resumen = dict.fromkeys(variante_ids, ResumenStockVariante(0, EstadoStock.AGOTADO))
    for stock in Stock.objects.filter(variante_id__in=list(resumen)):
        resumen[stock.variante_id] = ResumenStockVariante(
            max(stock.cantidad_vendible, 0), stock.estado
        )
    return resumen


def obtener_ids_variantes_con_stock():
    """Ids de las variantes que tienen al menos una unidad vendible."""
    return set(
        Stock.objects.filter(cantidad_disponible__gt=F("cantidad_reservada")).values_list(
            "variante_id", flat=True
        )
    )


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


def _asegurar_filas_de_stock():
    # Una variante sin fila de stock no saldría en el panel; se le crea con 0 unidades.
    faltantes = catalogo.obtener_ids_todas_las_variantes() - set(
        Stock.objects.values_list("variante_id", flat=True)
    )
    if faltantes:
        Stock.objects.bulk_create(
            [Stock(variante_id=variante_id) for variante_id in faltantes], ignore_conflicts=True
        )


def filtrar_stock_panel(estado=None, busqueda="", variante_id=None):
    _asegurar_filas_de_stock()
    stocks = filtrar_stock(estado)
    if variante_id is not None:
        stocks = stocks.filter(variante_id=variante_id)
    if busqueda.strip():
        stocks = stocks.filter(variante_id__in=catalogo.buscar_ids_variantes(busqueda))
    return stocks


def detallar_stock_panel(stocks):
    stocks = list(stocks)
    variantes = catalogo.obtener_variantes_por_ids(s.variante_id for s in stocks)
    imagenes = catalogo.obtener_imagenes_principales({v.producto_id for v in variantes.values()})
    resultado = []
    for stock in stocks:
        variante = variantes.get(stock.variante_id)
        imagen = imagenes.get(variante.producto_id) if variante else None
        resultado.append(
            StockPanelDatos(
                variante_id=stock.variante_id,
                producto=variante.producto_nombre if variante else None,
                tamano=variante.nombre if variante else None,
                sku=variante.sku if variante else None,
                imagen_url=imagen.url if imagen else None,
                disponible=stock.cantidad_disponible,
                reservado=stock.cantidad_reservada,
                vendible=stock.cantidad_vendible,
                umbral_stock_bajo=stock.umbral_stock_bajo,
                estado=stock.estado,
            )
        )
    return resultado


def resumir_inventario():
    _asegurar_filas_de_stock()
    conteo = Stock.objects.annotate(
        vendible=F("cantidad_disponible") - F("cantidad_reservada")
    ).aggregate(
        total_variantes=Count("pk"),
        agotados=Count("pk", filter=Q(vendible__lte=0)),
        stock_bajo=Count("pk", filter=Q(vendible__gt=0, vendible__lte=F("umbral_stock_bajo"))),
    )
    return ResumenInventario(**conteo)


def listar_stock_bajo(limite=10):
    """Las variantes con stock bajo, de menos a más unidades vendibles."""
    stocks = filtrar_stock_panel(EstadoStock.STOCK_BAJO).order_by("vendible", "variante_id")
    return detallar_stock_panel(stocks[:limite])


@transaction.atomic
def cambiar_umbral(variante_id, umbral, usuario_id, ip=None):
    _validar_cantidad(umbral, minimo=0)
    stock = _bloquear_o_crear(variante_id)
    anterior = stock.umbral_stock_bajo
    if umbral != anterior:
        stock.umbral_stock_bajo = umbral
        stock.save(update_fields=["umbral_stock_bajo", "fecha_actualizacion"])
        auditoria.registrar(
            auditoria.Accion.ACTUALIZAR,
            "inventario",
            usuario_id=usuario_id,
            objeto_tipo="variante",
            objeto_id=variante_id,
            descripcion=f"Mínimo de stock de la variante {variante_id}: {anterior} → {umbral}",
            datos_antes={"umbral_stock_bajo": anterior},
            datos_despues={"umbral_stock_bajo": umbral},
            ip=ip,
        )
    return detallar_stock_panel([stock])[0]


def detallar_movimientos(movimientos):
    """Movimientos con el nombre del producto y el tamaño, para el historial del panel."""
    movimientos = list(movimientos)
    variantes = catalogo.obtener_variantes_por_ids({m.variante_id for m in movimientos})
    return [
        MovimientoPanelDatos(
            id=m.pk,
            fecha=m.fecha,
            variante_id=m.variante_id,
            producto=getattr(variantes.get(m.variante_id), "producto_nombre", None),
            tamano=getattr(variantes.get(m.variante_id), "nombre", None),
            tipo=m.tipo,
            tipo_nombre=m.get_tipo_display(),
            cantidad=m.cantidad,
            stock_resultante=m.stock_resultante,
            motivo=m.motivo,
            referencia=m.referencia,
            usuario_id=m.usuario_id,
        )
        for m in movimientos
    ]


def filtrar_movimientos(variante_id=None, tipo=None, desde=None, hasta=None, busqueda=""):
    movimientos = MovimientoInventario.objects.all()
    if variante_id is not None:
        movimientos = movimientos.filter(variante_id=variante_id)
    if busqueda.strip():
        movimientos = movimientos.filter(variante_id__in=catalogo.buscar_ids_variantes(busqueda))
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


def crear_stock_inicial(variante_id):
    """Fila de stock en 0 para una variante nueva; si ya existe, no la toca."""
    Stock.objects.get_or_create(variante_id=variante_id)


def _auditar_movimiento(stock, anterior, descripcion, motivo, usuario_id, ip):
    # Los movimientos del sistema (ventas, reservas, cargas de prueba) no llevan usuario.
    if usuario_id is None:
        return
    auditoria.registrar(
        auditoria.Accion.ACTUALIZAR,
        "inventario",
        usuario_id=usuario_id,
        objeto_tipo="variante",
        objeto_id=stock.variante_id,
        descripcion=f"{descripcion} de la variante {stock.variante_id}: {motivo}",
        datos_antes={"disponible": anterior},
        datos_despues={"disponible": stock.cantidad_disponible},
        ip=ip,
    )


@transaction.atomic
def registrar_entrada(variante_id, cantidad, motivo, usuario_id=None, ip=None):
    _validar_cantidad(cantidad)
    stock = _bloquear_o_crear(variante_id)
    anterior = stock.cantidad_disponible
    stock.cantidad_disponible += cantidad
    _guardar(stock)
    _registrar(stock, TipoMovimiento.ENTRADA, cantidad, motivo, usuario_id=usuario_id)
    _auditar_movimiento(stock, anterior, "Entrada de stock", motivo, usuario_id, ip)
    return _a_datos(stock)


@transaction.atomic
def ajustar_stock(variante_id, nueva_cantidad, motivo, usuario_id=None, ip=None):
    _validar_cantidad(nueva_cantidad, minimo=0)
    stock = _bloquear_o_crear(variante_id)
    if nueva_cantidad < stock.cantidad_reservada:
        raise CantidadInvalida(
            f"La cantidad no puede ser menor que lo reservado ({stock.cantidad_reservada})."
        )
    anterior = stock.cantidad_disponible
    diferencia = nueva_cantidad - anterior
    if diferencia:
        stock.cantidad_disponible = nueva_cantidad
        _guardar(stock)
        tipo = TipoMovimiento.AJUSTE_POSITIVO if diferencia > 0 else TipoMovimiento.AJUSTE_NEGATIVO
        _registrar(stock, tipo, abs(diferencia), motivo, usuario_id=usuario_id)
        _auditar_movimiento(stock, anterior, "Ajuste de stock", motivo, usuario_id, ip)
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
