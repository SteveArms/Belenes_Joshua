"""
Interfaz pública del módulo catalogo (Productos, categorías navideñas e imágenes).

Otros módulos solo deben comunicarse con catalogo a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

import math
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import F, Prefetch, Q
from django.utils import timezone

from apps.catalogo.models import Categoria, ImagenProducto, Producto

PRODUCTOS_POR_PAGINA = 12

ORDENES = {
    "recientes": ("-fecha_creacion", "-id"),
    "precio_asc": ("precio", "id"),
    "precio_desc": ("-precio", "id"),
    "nombre": ("nombre", "id"),
}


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
    descripcion_corta: str
    precio: Decimal
    precio_anterior: Decimal | None
    porcentaje_descuento: int | None
    categoria_id: int
    categoria_nombre: str
    categoria_slug: str
    imagenes: tuple[ImagenDatos, ...]

    @property
    def imagen_principal(self):
        return self.imagenes[0] if self.imagenes else None


@dataclass(frozen=True)
class FiltrosProductos:
    categoria: str | None = None
    precio_min: Decimal | None = None
    precio_max: Decimal | None = None
    busqueda: str = ""
    con_descuento: bool = False
    orden: str = "recientes"


@dataclass(frozen=True)
class PaginaProductos:
    productos: list[ProductoDatos]
    total: int
    pagina: int
    total_paginas: int


class PaginaInvalida(Exception):
    pass


def _url_imagen(imagen):
    return imagen.build_url(fetch_format="auto", quality="auto")


def _porcentaje_descuento(precio, precio_anterior):
    if not precio_anterior or precio_anterior <= precio:
        return None
    porcentaje = (1 - precio / precio_anterior) * 100
    return int(porcentaje.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _visibles():
    hoy = timezone.localdate()
    return (
        Producto.objects.filter(activo=True, categoria__activa=True)
        .filter(Q(disponible_desde__isnull=True) | Q(disponible_desde__lte=hoy))
        .filter(Q(disponible_hasta__isnull=True) | Q(disponible_hasta__gte=hoy))
        .select_related("categoria")
        .prefetch_related(
            Prefetch(
                "imagenes", queryset=ImagenProducto.objects.order_by("-es_principal", "orden", "id")
            )
        )
    )


def _a_datos(producto):
    return ProductoDatos(
        id=producto.pk,
        nombre=producto.nombre,
        slug=producto.slug,
        descripcion=producto.descripcion,
        descripcion_corta=producto.descripcion_corta,
        precio=producto.precio,
        precio_anterior=producto.precio_anterior,
        porcentaje_descuento=_porcentaje_descuento(producto.precio, producto.precio_anterior),
        categoria_id=producto.categoria_id,
        categoria_nombre=producto.categoria.nombre,
        categoria_slug=producto.categoria.slug,
        imagenes=tuple(
            ImagenDatos(url=_url_imagen(imagen.imagen), texto_alternativo=imagen.texto_alternativo)
            for imagen in producto.imagenes.all()
        ),
    )


def obtener_categorias(solo_destacadas=False):
    categorias = Categoria.objects.filter(activa=True)
    if solo_destacadas:
        categorias = categorias.filter(es_destacada=True)
    return [
        CategoriaDatos(
            id=categoria.pk,
            nombre=categoria.nombre,
            slug=categoria.slug,
            descripcion=categoria.descripcion,
            imagen_url=_url_imagen(categoria.imagen) if categoria.imagen else None,
        )
        for categoria in categorias.order_by("orden", "nombre")
    ]


def obtener_productos_destacados(limite=8):
    productos = _visibles().filter(es_destacado=True).order_by("-fecha_creacion", "-id")[:limite]
    return [_a_datos(producto) for producto in productos]


def listar_productos(filtros=None, pagina=1, por_pagina=PRODUCTOS_POR_PAGINA):
    filtros = filtros or FiltrosProductos()
    productos = _visibles()

    if filtros.categoria:
        productos = productos.filter(categoria__slug=filtros.categoria)
    if filtros.precio_min is not None:
        productos = productos.filter(precio__gte=filtros.precio_min)
    if filtros.precio_max is not None:
        productos = productos.filter(precio__lte=filtros.precio_max)
    if filtros.busqueda:
        productos = productos.filter(
            Q(nombre__icontains=filtros.busqueda) | Q(descripcion__icontains=filtros.busqueda)
        )
    if filtros.con_descuento:
        productos = productos.filter(precio_anterior__gt=F("precio"))

    total = productos.count()
    total_paginas = max(1, math.ceil(total / por_pagina))
    if pagina < 1 or pagina > total_paginas:
        raise PaginaInvalida(f"La página {pagina} no existe; hay {total_paginas}.")

    inicio = (pagina - 1) * por_pagina
    pagina_actual = productos.order_by(*ORDENES[filtros.orden])[inicio : inicio + por_pagina]
    return PaginaProductos(
        productos=[_a_datos(producto) for producto in pagina_actual],
        total=total,
        pagina=pagina,
        total_paginas=total_paginas,
    )


def obtener_producto_por_slug(slug):
    producto = _visibles().filter(slug=slug).first()
    return _a_datos(producto) if producto else None


def obtener_producto_por_id(producto_id):
    producto = _visibles().filter(pk=producto_id).first()
    return _a_datos(producto) if producto else None


def obtener_productos_relacionados(producto, limite=4):
    relacionados = (
        _visibles()
        .filter(categoria_id=producto.categoria_id)
        .exclude(pk=producto.id)
        .order_by("-es_destacado", "-fecha_creacion", "-id")[:limite]
    )
    return [_a_datos(relacionado) for relacionado in relacionados]
