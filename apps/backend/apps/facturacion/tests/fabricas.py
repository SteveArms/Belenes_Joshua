from decimal import Decimal

from apps.facturacion.models import LineaPedido, MetodoEntrega, Pedido


def crear_pedido(**campos):
    datos = {
        "nombre_completo": "Ana Quispe",
        "telefono": "987654321",
        "metodo_entrega": MetodoEntrega.RECOJO_LOCAL,
        "subtotal": Decimal("39.80"),
        "costo_envio": Decimal("0.00"),
        "total": Decimal("39.80"),
    }
    datos.update(campos)
    return Pedido.objects.create(**datos)


def crear_linea(pedido, variante_id=1, precio="19.90", cantidad=2):
    precio = Decimal(precio)
    return LineaPedido.objects.create(
        pedido=pedido,
        variante_id=variante_id,
        nombre_producto="Esfera roja",
        nombre_variante="Nro 1",
        sku="esfera-roja-1",
        precio_unitario=precio,
        cantidad=cantidad,
        subtotal=precio * cantidad,
    )
