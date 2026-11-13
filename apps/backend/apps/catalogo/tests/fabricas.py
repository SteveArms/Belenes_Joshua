from decimal import Decimal

from apps.catalogo.models import Categoria, ImagenProducto, Producto


def crear_categoria(nombre="Adornos", **campos):
    return Categoria.objects.create(nombre=nombre, **campos)


def crear_producto(categoria=None, nombre="Esfera roja 8cm", **campos):
    campos.setdefault("precio", Decimal("19.90"))
    return Producto.objects.create(
        categoria=categoria or crear_categoria(nombre=f"Categoría de {nombre}"),
        nombre=nombre,
        **campos,
    )


def crear_imagen(producto, nombre="esfera.jpg", **campos):
    campos.setdefault("texto_alternativo", "Esfera roja brillante")
    return ImagenProducto.objects.create(
        producto=producto, imagen=f"catalogo/productos/{nombre}", **campos
    )
