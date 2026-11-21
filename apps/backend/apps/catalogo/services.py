"""
Interfaz pública del módulo catalogo (Productos, categorías navideñas e imágenes).

Otros módulos solo deben comunicarse con catalogo a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

import math
import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Exists, F, Min, OuterRef, Prefetch, Q, Subquery
from django.utils import timezone
from django.utils.text import slugify

from apps.catalogo.models import Categoria, ImagenProducto, Producto, VarianteProducto

PRODUCTOS_POR_PAGINA = 12
NOMBRE_UNICO = "Único"

ORDENES = {
    "recientes": ("-fecha_creacion", "-id"),
    "precio_asc": ("precio_orden", "id"),
    "precio_desc": ("-precio_orden", "id"),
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
    subcategorias: tuple["CategoriaDatos", ...] = ()


@dataclass(frozen=True)
class CategoriaPadreDatos:
    nombre: str
    slug: str


@dataclass(frozen=True)
class VarianteDatos:
    id: int
    nombre: str
    slug: str
    sku: str
    precio: Decimal
    precio_anterior: Decimal | None
    porcentaje_descuento: int | None
    alto_cm: Decimal | None
    ancho_cm: Decimal | None
    producto_id: int
    producto_nombre: str
    producto_slug: str


@dataclass(frozen=True)
class TamanoDatos:
    nombre: str
    slug: str


@dataclass(frozen=True)
class ProductoDatos:
    id: int
    nombre: str
    slug: str
    descripcion: str
    descripcion_corta: str
    precio_desde: Decimal
    precio_anterior: Decimal | None
    porcentaje_descuento: int | None
    tiene_varios_tamanos: bool
    categoria_id: int
    categoria_nombre: str
    categoria_slug: str
    categoria_padre: CategoriaPadreDatos | None
    imagenes: tuple[ImagenDatos, ...]
    variantes: tuple[VarianteDatos, ...]

    @property
    def imagen_principal(self):
        return self.imagenes[0] if self.imagenes else None


@dataclass(frozen=True)
class FiltrosProductos:
    categoria: str | None = None
    tamano: str | None = None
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


def _clave_natural(texto):
    return [int(parte) if parte.isdigit() else parte.lower() for parte in re.split(r"(\d+)", texto)]


def _variantes_activas():
    return VarianteProducto.objects.filter(activa=True)


def _productos_visibles():
    hoy = timezone.localdate()
    return (
        Producto.objects.filter(activo=True, categoria__activa=True)
        .filter(Q(categoria__padre__isnull=True) | Q(categoria__padre__activa=True))
        .filter(Q(disponible_desde__isnull=True) | Q(disponible_desde__lte=hoy))
        .filter(Q(disponible_hasta__isnull=True) | Q(disponible_hasta__gte=hoy))
        .filter(Exists(_variantes_activas().filter(producto=OuterRef("pk"))))
    )


def _visibles():
    return (
        _productos_visibles()
        .select_related("categoria__padre")
        .prefetch_related(
            Prefetch(
                "imagenes", queryset=ImagenProducto.objects.order_by("-es_principal", "orden", "id")
            ),
            Prefetch("variantes", queryset=_variantes_activas().order_by("orden", "id")),
        )
    )


def _variante_a_datos(variante, producto):
    return VarianteDatos(
        id=variante.pk,
        nombre=variante.nombre,
        slug=slugify(variante.nombre),
        sku=variante.sku,
        precio=variante.precio,
        precio_anterior=variante.precio_anterior,
        porcentaje_descuento=_porcentaje_descuento(variante.precio, variante.precio_anterior),
        alto_cm=variante.alto_cm,
        ancho_cm=variante.ancho_cm,
        producto_id=producto.pk,
        producto_nombre=producto.nombre,
        producto_slug=producto.slug,
    )


def _a_datos(producto):
    variantes = tuple(_variante_a_datos(v, producto) for v in producto.variantes.all())
    descuentos = [v.porcentaje_descuento for v in variantes if v.porcentaje_descuento]
    padre = producto.categoria.padre
    return ProductoDatos(
        id=producto.pk,
        nombre=producto.nombre,
        slug=producto.slug,
        descripcion=producto.descripcion,
        descripcion_corta=producto.descripcion_corta,
        precio_desde=min(v.precio for v in variantes),
        precio_anterior=variantes[0].precio_anterior if len(variantes) == 1 else None,
        porcentaje_descuento=max(descuentos) if descuentos else None,
        tiene_varios_tamanos=len(variantes) > 1,
        categoria_id=producto.categoria_id,
        categoria_nombre=producto.categoria.nombre,
        categoria_slug=producto.categoria.slug,
        categoria_padre=CategoriaPadreDatos(nombre=padre.nombre, slug=padre.slug)
        if padre
        else None,
        imagenes=tuple(
            ImagenDatos(url=_url_imagen(imagen.imagen), texto_alternativo=imagen.texto_alternativo)
            for imagen in producto.imagenes.all()
        ),
        variantes=variantes,
    )


def _categoria_a_datos(categoria, subcategorias=()):
    return CategoriaDatos(
        id=categoria.pk,
        nombre=categoria.nombre,
        slug=categoria.slug,
        descripcion=categoria.descripcion,
        imagen_url=_url_imagen(categoria.imagen) if categoria.imagen else None,
        subcategorias=tuple(_categoria_a_datos(sub) for sub in subcategorias),
    )


def obtener_categorias(solo_destacadas=False):
    categorias = Categoria.objects.filter(activa=True).filter(
        Q(padre__isnull=True) | Q(padre__activa=True)
    )
    if solo_destacadas:
        categorias = categorias.filter(es_destacada=True)
    return [_categoria_a_datos(categoria) for categoria in categorias.order_by("orden", "nombre")]


def obtener_arbol_categorias():
    principales = (
        Categoria.objects.filter(activa=True, padre__isnull=True)
        .prefetch_related(
            Prefetch(
                "subcategorias",
                queryset=Categoria.objects.filter(activa=True).order_by("orden", "nombre"),
            )
        )
        .order_by("orden", "nombre")
    )
    return [_categoria_a_datos(c, c.subcategorias.all()) for c in principales]


def obtener_tamanos_disponibles():
    nombres = (
        _variantes_activas()
        .filter(producto__in=_productos_visibles())
        .exclude(nombre=NOMBRE_UNICO)
        .order_by()
        .values_list("nombre", flat=True)
        .distinct()
    )
    por_slug = {}
    for nombre in sorted(nombres, key=_clave_natural):
        por_slug.setdefault(slugify(nombre), nombre)
    return [TamanoDatos(nombre=nombre, slug=slug) for slug, nombre in por_slug.items()]


def _nombres_de_tamano(slug):
    nombres = _variantes_activas().order_by().values_list("nombre", flat=True).distinct()
    return [nombre for nombre in nombres if slugify(nombre) == slug]


def obtener_productos_destacados(limite=8):
    productos = _visibles().filter(es_destacado=True).order_by("-fecha_creacion", "-id")[:limite]
    return [_a_datos(producto) for producto in productos]


def listar_productos(filtros=None, pagina=1, por_pagina=PRODUCTOS_POR_PAGINA):
    filtros = filtros or FiltrosProductos()
    productos = _visibles()

    if filtros.categoria:
        productos = productos.filter(
            Q(categoria__slug=filtros.categoria) | Q(categoria__padre__slug=filtros.categoria)
        )
    if filtros.busqueda:
        productos = productos.filter(
            Q(nombre__icontains=filtros.busqueda) | Q(descripcion__icontains=filtros.busqueda)
        )

    coincidentes = _variantes_activas().filter(producto=OuterRef("pk"))
    if filtros.tamano:
        coincidentes = coincidentes.filter(nombre__in=_nombres_de_tamano(filtros.tamano))
    if filtros.precio_min is not None:
        coincidentes = coincidentes.filter(precio__gte=filtros.precio_min)
    if filtros.precio_max is not None:
        coincidentes = coincidentes.filter(precio__lte=filtros.precio_max)
    if filtros.con_descuento:
        coincidentes = coincidentes.filter(precio_anterior__gt=F("precio"))
    if (
        filtros.tamano
        or filtros.precio_min is not None
        or filtros.precio_max is not None
        or filtros.con_descuento
    ):
        productos = productos.filter(Exists(coincidentes))

    total = productos.count()
    total_paginas = max(1, math.ceil(total / por_pagina))
    if pagina < 1 or pagina > total_paginas:
        raise PaginaInvalida(f"La página {pagina} no existe; hay {total_paginas}.")

    if filtros.orden in ("precio_asc", "precio_desc"):
        precio_minimo = (
            _variantes_activas()
            .filter(producto=OuterRef("pk"))
            .values("producto")
            .annotate(minimo=Min("precio"))
            .values("minimo")
        )
        productos = productos.annotate(precio_orden=Subquery(precio_minimo))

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


def obtener_variante_por_id(variante_id):
    variante = (
        _variantes_activas()
        .filter(pk=variante_id, producto__in=_productos_visibles())
        .select_related("producto")
        .first()
    )
    return _variante_a_datos(variante, variante.producto) if variante else None


def obtener_variantes_por_ids(variante_ids):
    """Para administración: incluye variantes y productos inactivos u ocultos."""
    variantes = VarianteProducto.objects.filter(pk__in=list(variante_ids)).select_related(
        "producto"
    )
    return {variante.pk: _variante_a_datos(variante, variante.producto) for variante in variantes}


def obtener_ids_todas_las_variantes():
    """Para administración: todas las variantes, activas o no."""
    return set(VarianteProducto.objects.values_list("pk", flat=True))


def obtener_ids_variantes_disponibles(variante_ids):
    """Ids de las variantes activas de productos visibles: las que se pueden comprar."""
    return set(
        _variantes_activas()
        .filter(pk__in=list(variante_ids), producto__in=_productos_visibles())
        .values_list("pk", flat=True)
    )


def obtener_imagenes_principales(producto_ids):
    """Devuelve {producto_id: ImagenDatos}; los productos sin imágenes no aparecen."""
    principales = {}
    imagenes = ImagenProducto.objects.filter(producto_id__in=list(producto_ids)).order_by(
        "producto_id", "-es_principal", "orden", "id"
    )
    for imagen in imagenes:
        if imagen.producto_id not in principales:
            principales[imagen.producto_id] = ImagenDatos(
                url=_url_imagen(imagen.imagen), texto_alternativo=imagen.texto_alternativo
            )
    return principales


def obtener_variantes_por_slug_producto(slugs):
    """Para administración y datos de prueba: incluye variantes inactivas."""
    variantes = (
        VarianteProducto.objects.filter(producto__slug__in=list(slugs))
        .select_related("producto")
        .order_by("producto__slug", "orden", "id")
    )
    resultado = {}
    for variante in variantes:
        resultado.setdefault(variante.producto.slug, []).append(
            _variante_a_datos(variante, variante.producto)
        )
    return resultado


def obtener_ids_variantes_activas(producto_ids):
    ids_por_producto = {producto_id: [] for producto_id in producto_ids}
    variantes = (
        _variantes_activas()
        .filter(producto_id__in=list(ids_por_producto))
        .order_by("orden", "id")
        .values_list("producto_id", "pk")
    )
    for producto_id, variante_id in variantes:
        ids_por_producto[producto_id].append(variante_id)
    return ids_por_producto


def buscar_ids_variantes(texto):
    texto = texto.strip()
    if not texto:
        return []
    return list(
        VarianteProducto.objects.filter(
            Q(sku__icontains=texto)
            | Q(nombre__icontains=texto)
            | Q(producto__nombre__icontains=texto)
        ).values_list("pk", flat=True)
    )


def obtener_productos_relacionados(producto, limite=4):
    relacionados = (
        _visibles()
        .filter(categoria_id=producto.categoria_id)
        .exclude(pk=producto.id)
        .order_by("-es_destacado", "-fecha_creacion", "-id")[:limite]
    )
    return [_a_datos(relacionado) for relacionado in relacionados]
