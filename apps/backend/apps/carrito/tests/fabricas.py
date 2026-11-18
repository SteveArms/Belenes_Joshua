import uuid
from decimal import Decimal

from apps.carrito.models import Carrito, ItemCarrito


def crear_carrito(usuario_id=None, **campos):
    if usuario_id is None:
        campos.setdefault("token_invitado", uuid.uuid4())
    return Carrito.objects.create(usuario_id=usuario_id, **campos)


def crear_item(carrito, variante_id, cantidad=1, precio="19.90"):
    return ItemCarrito.objects.create(
        carrito=carrito,
        variante_id=variante_id,
        cantidad=cantidad,
        precio_al_agregar=Decimal(precio),
    )
