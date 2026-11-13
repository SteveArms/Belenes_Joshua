"""
Interfaz pública del módulo catalogo (Productos, categorías navideñas e imágenes).

Otros módulos solo deben comunicarse con catalogo a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Q
from django.utils import timezone

from apps.catalogo.models import Categoria, Producto


@dataclass(frozen=True)
class ImagenDatos:
    url: str
    texto_alternativo: str


@dataclass(frozen=True)
class CategoriaDatos:
    id: int
    nombre: str
    slug: str
    descripcion: str
    imagen_url: str | None


@dataclass(frozen=True)
class ProductoDatos:
    id: int
    nombre: str
    slug: str
    descripcion: str
    precio: Decimal
    precio_anterior: Decimal | None
    porcentaje_descuento: int | None
    categoria_id: int
    categoria_nombre: str
    categoria_slug: str
    imagen_principal: ImagenDatos | None
    disponible: bool


def _en_temporada(fecha):
    return (Q(disponible_desde__isnull=True) | Q(disponible_desde__lte=fecha)) & (
        Q(disponible_hasta__isnull=True) | Q(disponible_hasta__gte=fecha)
    )


def _porcentaje_descuento(precio, precio_anterior):
    if not precio_anterior or precio_anterior <= precio:
        return None
    porcentaje = (1 - precio / precio_anterior) * 100
    return int(porcentaje.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _esta_disponible(producto, hoy):
    return (
        producto.activo
        and producto.categoria.activa
        and (producto.disponible_desde is None or producto.disponible_desde <= hoy)
        and (producto.disponible_hasta is None or producto.disponible_hasta >= hoy)
    )


def _con_imagenes(queryset):
    # El ordering de ImagenProducto pone la principal primero; si no hay, la de menor orden.
    return queryset.select_related("categoria").prefetch_related("imagenes")


def _a_datos(producto, hoy):
    imagenes = list(producto.imagenes.all())
    principal = imagenes[0] if imagenes else None
    return ProductoDatos(
        id=producto.pk,
        nombre=producto.nombre,
        slug=producto.slug,
        descripcion=producto.descripcion,
        precio=producto.precio,
        precio_anterior=producto.precio_anterior,
        porcentaje_descuento=_porcentaje_descuento(producto.precio, producto.precio_anterior),
        categoria_id=producto.categoria_id,
        categoria_nombre=producto.categoria.nombre,
        categoria_slug=producto.categoria.slug,
        imagen_principal=(
            ImagenDatos(url=principal.imagen.url, texto_alternativo=principal.texto_alternativo)
            if principal
            else None
        ),
        disponible=_esta_disponible(producto, hoy),
    )


def obtener_categorias_destacadas():
    """Categorías activas marcadas como destacadas, en el orden configurado."""
    categorias = Categoria.objects.filter(activa=True, es_destacada=True).order_by(
        "orden", "nombre"
    )
    return [
        CategoriaDatos(
            id=categoria.pk,
            nombre=categoria.nombre,
            slug=categoria.slug,
            descripcion=categoria.descripcion,
            imagen_url=categoria.imagen.url if categoria.imagen else None,
        )
        for categoria in categorias
    ]


def obtener_productos_destacados(limite=8):
    """Productos destacados, activos, de categoría activa y dentro de su temporada."""
    hoy = timezone.localdate()
    productos = _con_imagenes(
        Producto.objects.filter(es_destacado=True, activo=True, categoria__activa=True)
        .filter(_en_temporada(hoy))
        .order_by("-fecha_creacion", "-id")
    )[:limite]
    return [_a_datos(producto, hoy) for producto in productos]


def obtener_producto_por_id(producto_id):
    """
    Devuelve ProductoDatos o None si no existe. Incluye productos inactivos o fuera de
    temporada: quien lo use debe comprobar `disponible` antes de venderlo.
    """
    producto = _con_imagenes(Producto.objects.filter(pk=producto_id)).first()
    if producto is None:
        return None
    return _a_datos(producto, timezone.localdate())
