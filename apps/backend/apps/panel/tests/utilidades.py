from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.facturacion.models import EstadoPedido, HistorialEstadoPedido
from apps.facturacion.tests.fabricas import crear_pedido
from apps.usuarios import services as usuarios

Usuario = get_user_model()
LIMA = ZoneInfo("America/Lima")
ROLES = ("administrador", "catalogo", "inventario", "pedidos")


def en_lima(anio, mes, dia, hora=12, minuto=0):
    return datetime(anio, mes, dia, hora, minuto, tzinfo=LIMA)


def crear_personal(rol, email=None):
    email = email or f"{rol}@tienda.pe"
    Usuario.objects.create_user(email=email, password="Clave-segura-1")
    usuarios.asignar_rol(email, rol)
    return Usuario.objects.get(email=email)


def crear_cliente(email="cliente@correo.pe", **campos):
    return Usuario.objects.create_user(email=email, password="Clave-segura-1", **campos)


def cliente_api(usuario=None):
    cliente = APIClient()
    if usuario is not None:
        cliente.force_authenticate(usuario)
    return cliente


def crear_venta(total, fecha_pago, estado=EstadoPedido.PAGADO, **campos):
    """Pedido cobrado el día `fecha_pago` (el historial manda en las métricas de ventas)."""
    total = Decimal(total)
    pedido = crear_pedido(subtotal=total, total=total, estado=estado, **campos)
    cambio = HistorialEstadoPedido.objects.create(
        pedido=pedido, estado_anterior=EstadoPedido.CONFIRMADO, estado_nuevo=EstadoPedido.PAGADO
    )
    HistorialEstadoPedido.objects.filter(pk=cambio.pk).update(fecha=fecha_pago)
    return pedido
