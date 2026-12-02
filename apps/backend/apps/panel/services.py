"""Métricas del inicio del panel: combina los servicios de facturación, inventario y contacto."""

from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.utils import timezone

from apps.contacto import services as contacto
from apps.facturacion import services as facturacion
from apps.inventario import services as inventario
from apps.usuarios import services as usuarios

VENTANA_PROMEDIO = 7
DIAS_SERIES = (30, 7)
CENTIMOS = Decimal("0.01")


def _porcentaje(parte, total):
    if not total:
        return None
    return float((parte * 100 / total).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def variacion_porcentual(actual, anterior):
    """None si el día anterior no hubo ventas: no hay base para comparar."""
    if not anterior:
        return None
    return _porcentaje(actual - anterior, anterior)


def armar_serie(por_dia, dias, ventana=VENTANA_PROMEDIO):
    """
    Toma {fecha: total} ordenado (con ventana - 1 días previos al período) y devuelve
    los últimos `dias` con su promedio móvil de `ventana` días.
    """
    fechas = list(por_dia)
    totales = list(por_dia.values())
    inicio = len(fechas) - dias
    puntos = []
    for i in range(inicio, len(fechas)):
        tramo = totales[max(0, i - ventana + 1) : i + 1]
        promedio = (sum(tramo, Decimal("0")) / ventana).quantize(CENTIMOS, ROUND_HALF_UP)
        puntos.append({"fecha": fechas[i], "total": totales[i], "promedio_movil": promedio})
    return {
        "dias": dias,
        "desde": fechas[inicio],
        "hasta": fechas[-1],
        "total": sum((p["total"] for p in puntos), Decimal("0.00")),
        "ventana_promedio": ventana,
        "puntos": puntos,
    }


def _metricas_pedidos(ahora):
    resumen = facturacion.resumir_pendientes(ahora)
    return {
        "pendientes": resumen.total,
        "urgentes": resumen.urgentes,
        "horas_urgente": facturacion.HORAS_URGENTE,
    }


def _metricas_ventas(hoy):
    ayer = hoy - timedelta(days=1)
    mas_larga = max(DIAS_SERIES)
    por_dia = facturacion.ventas_por_dia(
        hoy - timedelta(days=mas_larga + VENTANA_PROMEDIO - 2), hoy
    )
    ventas_hoy, ventas_ayer = por_dia[hoy], por_dia[ayer]
    mes = facturacion.total_ventas(hoy.replace(day=1), hoy)
    meta = facturacion.obtener_configuracion().meta_ventas_mensual
    series = {f"serie_{dias}_dias": armar_serie(por_dia, dias) for dias in DIAS_SERIES}
    return {
        "hoy": ventas_hoy,
        "ayer": ventas_ayer,
        "variacion_porcentaje": variacion_porcentual(ventas_hoy, ventas_ayer),
        "mes": mes,
        "meta_mensual": meta,
        "porcentaje_meta": _porcentaje(mes, meta),
        **series,
    }


def _metricas_inventario():
    return {
        "stock_bajo": inventario.resumir_inventario().stock_bajo,
        "variantes": inventario.listar_stock_bajo(),
    }


def obtener_metricas(usuario, ahora=None):
    """Cada bloque es None si el usuario no tiene la capacidad que lo habilita."""
    ahora = ahora or timezone.now()
    hoy = timezone.localdate(ahora)
    capacidades = usuarios.obtener_acceso(usuario).capacidades
    puede_pedidos = usuarios.PEDIDOS_GESTIONAR in capacidades
    return {
        "pedidos": _metricas_pedidos(ahora) if puede_pedidos else None,
        "ventas": _metricas_ventas(hoy) if puede_pedidos else None,
        "inventario": (
            _metricas_inventario() if usuarios.INVENTARIO_GESTIONAR in capacidades else None
        ),
        "contacto": (
            {"nuevos": contacto.contar_nuevos()}
            if usuarios.CONTACTO_GESTIONAR in capacidades
            else None
        ),
    }
