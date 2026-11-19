from decimal import Decimal

from django.core.cache import cache

from apps.carrito import services as carrito
from apps.catalogo.tests.fabricas import crear_producto
from apps.facturacion.models import ConfiguracionTienda, LineaPedido, MetodoEntrega, Pedido
from apps.inventario import services as inventario

CLIENTE = {
    "nombre_completo": "Ana Quispe",
    "telefono": "987654321",
    "email": "ana@correo.pe",
    "notas": "",
}
DIRECCION = {
    "direccion": "Av. Los Pinos 123",
    "distrito": "Miraflores",
    "referencia": "Frente al parque",
}
NUMERO_WHATSAPP = "51987654321"


def configurar_tienda(**campos):
    cache.clear()
    configuracion = ConfiguracionTienda.objects.get_or_create(pk=1)[0]
    configuracion.numero_whatsapp = NUMERO_WHATSAPP
    for campo, valor in campos.items():
        setattr(configuracion, campo, valor)
    configuracion.save()
    return configuracion


def crear_variante_con_stock(nombre, precio="19.90", tamano="Único", stock=5):
    producto = crear_producto(nombre=nombre, variantes=[{"nombre": tamano, "precio": precio}])
    variante = producto.variantes.get()
    if stock:
        inventario.ajustar_stock(variante.pk, stock, "Prueba")
    return variante


def crear_carrito_con(*items, usuario_id=None):
    nuevo = carrito.obtener_o_crear_carrito(usuario_id=usuario_id)
    for variante, cantidad in items:
        carrito.agregar_item(nuevo, variante.pk, cantidad)
    return nuevo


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
