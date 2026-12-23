from decimal import Decimal

from apps.catalogo.models import Categoria, Producto, VarianteProducto


def crear_categoria(nombre="Adornos", **campos):
    return Categoria.objects.create(nombre=nombre, **campos)


def crear_variante(producto, nombre="Único", precio="19.90", precio_anterior=None, **campos):
    return VarianteProducto.objects.create(
        producto=producto,
        nombre=nombre,
        precio=Decimal(precio),
        precio_anterior=Decimal(precio_anterior) if precio_anterior else None,
        **campos,
    )


def crear_producto(
    categoria=None,
    nombre="Esfera roja 8cm",
    precio="19.90",
    precio_anterior=None,
    variantes=None,
    **campos,
):
    producto = Producto.objects.create(
        categoria=categoria or crear_categoria(nombre=f"Categoría de {nombre}"),
        nombre=nombre,
        **campos,
    )
    if variantes is None:
        variantes = [{"precio": precio, "precio_anterior": precio_anterior}]
    for orden, variante in enumerate(variantes):
        crear_variante(producto, **{"orden": orden, **variante})
    return producto


def crear_imagen(producto, nombre="esfera.jpg", texto_alternativo="Esfera roja brillante"):
    producto.imagen = f"catalogo/productos/{nombre}"
    producto.texto_alternativo = texto_alternativo
    producto.save(update_fields=["imagen", "texto_alternativo"])
    return producto
