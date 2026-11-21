"""
Interfaz pública del módulo catalogo (Productos, categorías navideñas e imágenes).

Otros módulos solo deben comunicarse con catalogo a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

import logging
import math
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

import cloudinary.exceptions
import cloudinary.uploader
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Exists, F, Max, Min, OuterRef, Prefetch, Q, Subquery
from django.utils import timezone
from django.utils.text import slugify

from apps.auditoria import services as auditoria
from apps.catalogo.campos import validar_archivo_imagen
from apps.catalogo.excepciones import (
    DatosCatalogoInvalidos,
    ErrorAlSubirImagen,
    ImagenInvalida,
    NoEncontrado,
    OrdenInvalido,
    SinVarianteActiva,
)
from apps.catalogo.models import Categoria, ImagenProducto, Producto, VarianteProducto
from apps.core import revalidacion
from apps.core.services import CARPETA_CLOUDINARY as CARPETA_IMAGENES_BASE
from apps.inventario import services as inventario

logger = logging.getLogger(__name__)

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


# Gestión del catálogo desde el panel

ETIQUETA_CACHE = "catalogo"
CARPETA_PRODUCTOS = "belenes-joshua/productos"
SEPARADOR_RUTA = " › "
CAMPOS_CATEGORIA = ("nombre", "padre_id", "descripcion", "orden", "es_destacada", "activa")
CAMPOS_PRODUCTO = (
    "nombre",
    "slug",
    "categoria_id",
    "descripcion",
    "descripcion_corta",
    "es_destacado",
    "activo",
    "disponible_desde",
    "disponible_hasta",
)
CAMPOS_VARIANTE = (
    "nombre",
    "sku",
    "precio",
    "precio_anterior",
    "alto_cm",
    "ancho_cm",
    "orden",
    "activa",
)
CAMPOS_IMAGEN = ("public_id", "texto_alternativo", "orden", "es_principal")
# En la API los ForeignKey se envían como "<campo>_id".
CAMPOS_API = {"padre": "padre_id", "categoria": "categoria_id", "__all__": "non_field_errors"}
ORDENES_PANEL = {
    "recientes": ("-fecha_creacion", "-id"),
    "antiguos": ("fecha_creacion", "id"),
    "nombre": ("nombre", "id"),
    "-nombre": ("-nombre", "id"),
    "precio": ("precio_min", "id"),
    "-precio": ("-precio_min", "id"),
}


@dataclass(frozen=True)
class CategoriaPanelDatos:
    id: int
    nombre: str
    slug: str
    padre_id: int | None
    descripcion: str
    orden: int
    es_destacada: bool
    activa: bool
    cantidad_productos: int
    subcategorias: tuple


@dataclass(frozen=True)
class ResumenCatalogo:
    total_productos: int
    activos: int
    con_stock_bajo: int
    valorizacion: Decimal


@dataclass(frozen=True)
class ProductoPanelResumen:
    id: int
    nombre: str
    slug: str
    sku: str | None
    miniatura_url: str | None
    categoria_id: int
    categoria_ruta: str
    precio_min: Decimal | None
    precio_max: Decimal | None
    cantidad_tamanos: int
    stock_total: int
    # "ok", "stock_bajo" o "agotado", según sus variantes activas.
    estado_stock: str
    activo: bool
    es_destacado: bool


@dataclass(frozen=True)
class VariantePanelDatos:
    id: int
    nombre: str
    sku: str
    precio: Decimal
    precio_anterior: Decimal | None
    alto_cm: Decimal | None
    ancho_cm: Decimal | None
    orden: int
    activa: bool
    stock: int


@dataclass(frozen=True)
class ImagenPanelDatos:
    id: int
    url: str
    public_id: str
    texto_alternativo: str
    orden: int
    es_principal: bool


@dataclass(frozen=True)
class ProductoPanelDetalle:
    id: int
    nombre: str
    slug: str
    categoria_id: int
    categoria_ruta: str
    descripcion: str
    descripcion_corta: str
    es_destacado: bool
    activo: bool
    disponible_desde: date | None
    disponible_hasta: date | None
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    stock_total: int
    variantes: tuple
    imagenes: tuple


def _instantanea(objeto, campos):
    return {
        campo: objeto.imagen.public_id if campo == "public_id" else getattr(objeto, campo)
        for campo in campos
    }


def _cambios(antes, despues):
    return {campo for campo in despues if antes.get(campo) != despues[campo]}


def _auditar(accion, tipo, objeto_id, descripcion, usuario_id, ip, antes=None, despues=None):
    auditoria.registrar(
        accion,
        "catalogo",
        usuario_id=usuario_id,
        objeto_tipo=tipo,
        objeto_id=objeto_id,
        descripcion=descripcion,
        datos_antes=antes,
        datos_despues=despues,
        ip=ip,
    )
    revalidacion.revalidar_frontend(ETIQUETA_CACHE)


def _auditar_edicion(tipo, objeto, campos, antes, campo_activo, descripcion, usuario_id, ip):
    despues = _instantanea(objeto, campos)
    cambios = _cambios(antes, despues)
    if not cambios:
        return
    if campo_activo and cambios == {campo_activo}:
        accion = auditoria.Accion.ACTIVAR if despues[campo_activo] else auditoria.Accion.DESACTIVAR
    else:
        accion = auditoria.Accion.ACTUALIZAR
    _auditar(accion, tipo, objeto.pk, descripcion, usuario_id, ip, antes, despues)


def _validar_y_guardar(objeto):
    try:
        objeto.full_clean()
    except ValidationError as error:
        campos = {
            CAMPOS_API.get(campo, campo): mensajes for campo, mensajes in error.message_dict.items()
        }
        raise DatosCatalogoInvalidos(campos) from error
    objeto.save()


def _asignar(objeto, datos, campos):
    for campo in campos:
        if campo in datos:
            setattr(objeto, campo, datos[campo])


def _exigir_existe(modelo, pk, campo, mensaje):
    if pk is not None and not modelo.objects.filter(pk=pk).exists():
        raise DatosCatalogoInvalidos({campo: [mensaje]})


def _bloquear(queryset, pk, mensaje):
    objeto = queryset.select_for_update().filter(pk=pk).first()
    if objeto is None:
        raise NoEncontrado(mensaje)
    return objeto


def _bloquear_producto(producto_id):
    return _bloquear(Producto.objects.all(), producto_id, "El producto no existe.")


def _ruta_categoria(categoria):
    if categoria.padre_id:
        return f"{categoria.padre.nombre}{SEPARADOR_RUTA}{categoria.nombre}"
    return categoria.nombre


# Categorías


def _categoria_panel(categoria, subcategorias=()):
    return CategoriaPanelDatos(
        id=categoria.pk,
        nombre=categoria.nombre,
        slug=categoria.slug,
        padre_id=categoria.padre_id,
        descripcion=categoria.descripcion,
        orden=categoria.orden,
        es_destacada=categoria.es_destacada,
        activa=categoria.activa,
        cantidad_productos=categoria.cantidad_productos,
        subcategorias=tuple(_categoria_panel(sub) for sub in subcategorias),
    )


def listar_categorias_panel():
    """Árbol completo, incluidas las inactivas, para selectores y el modal de categorías."""
    categorias = list(
        Categoria.objects.annotate(cantidad_productos=Count("productos")).order_by(
            "orden", "nombre"
        )
    )
    hijas = defaultdict(list)
    for categoria in categorias:
        if categoria.padre_id:
            hijas[categoria.padre_id].append(categoria)
    return [_categoria_panel(c, hijas[c.pk]) for c in categorias if c.padre_id is None]


def obtener_categoria_panel(categoria_id):
    categoria = (
        Categoria.objects.annotate(cantidad_productos=Count("productos"))
        .filter(pk=categoria_id)
        .first()
    )
    if categoria is None:
        raise NoEncontrado("La categoría no existe.")
    subcategorias = Categoria.objects.annotate(cantidad_productos=Count("productos")).filter(
        padre_id=categoria.pk
    )
    return _categoria_panel(categoria, subcategorias.order_by("orden", "nombre"))


def _guardar_categoria(categoria, datos):
    _exigir_existe(Categoria, datos.get("padre_id"), "padre_id", "La categoría padre no existe.")
    _asignar(categoria, datos, CAMPOS_CATEGORIA)
    _validar_y_guardar(categoria)


@transaction.atomic
def crear_categoria(datos, usuario_id, ip=None):
    categoria = Categoria()
    _guardar_categoria(categoria, datos)
    _auditar(
        auditoria.Accion.CREAR,
        "categoria",
        categoria.pk,
        f"Categoría creada: {categoria.nombre}",
        usuario_id,
        ip,
        despues=_instantanea(categoria, CAMPOS_CATEGORIA),
    )
    return obtener_categoria_panel(categoria.pk)


@transaction.atomic
def editar_categoria(categoria_id, datos, usuario_id, ip=None):
    categoria = _bloquear(Categoria.objects.all(), categoria_id, "La categoría no existe.")
    antes = _instantanea(categoria, CAMPOS_CATEGORIA)
    _guardar_categoria(categoria, datos)
    _auditar_edicion(
        "categoria",
        categoria,
        CAMPOS_CATEGORIA,
        antes,
        "activa",
        f"Categoría editada: {categoria.nombre}",
        usuario_id,
        ip,
    )
    return obtener_categoria_panel(categoria.pk)


# Productos


def _productos_panel():
    return Producto.objects.select_related("categoria__padre").annotate(
        precio_min=Min("variantes__precio"),
        precio_max=Max("variantes__precio"),
        cantidad_tamanos=Count("variantes", distinct=True),
    )


def filtrar_productos_panel(
    busqueda="", categoria_id=None, activo=None, destacado=None, sin_stock=None, orden="recientes"
):
    """Queryset para paginar; se convierte con detallar_productos_panel."""
    productos = _productos_panel()
    texto = (busqueda or "").strip()
    if texto:
        sku = VarianteProducto.objects.filter(producto=OuterRef("pk"), sku__icontains=texto)
        productos = productos.filter(Q(nombre__icontains=texto) | Q(Exists(sku)))
    if categoria_id is not None:
        productos = productos.filter(
            Q(categoria_id=categoria_id) | Q(categoria__padre_id=categoria_id)
        )
    if activo is not None:
        productos = productos.filter(activo=activo)
    if destacado is not None:
        productos = productos.filter(es_destacado=destacado)
    if sin_stock is not None:
        con_stock = VarianteProducto.objects.filter(
            producto=OuterRef("pk"), pk__in=inventario.obtener_ids_variantes_con_stock()
        )
        productos = (
            productos.exclude(Exists(con_stock))
            if sin_stock
            else productos.filter(Exists(con_stock))
        )
    return productos.order_by(*ORDENES_PANEL.get(orden, ORDENES_PANEL["recientes"]))


@dataclass
class _StockProducto:
    total: int = 0
    estado: str = "agotado"
    sku: str | None = None


def _estado_producto(estados_activas):
    if not estados_activas or all(e == "agotado" for e in estados_activas):
        return "agotado"
    return "ok" if all(e == "ok" for e in estados_activas) else "stock_bajo"


def _stock_por_producto(producto_ids):
    """Stock total, estado y SKU principal por producto, con una sola consulta a inventario."""
    variantes = list(
        VarianteProducto.objects.filter(producto_id__in=list(producto_ids))
        .order_by("orden", "id")
        .values_list("producto_id", "pk", "sku", "activa")
    )
    resumen = inventario.obtener_resumen_stock([pk for _, pk, _, _ in variantes])
    productos = defaultdict(_StockProducto)
    estados = defaultdict(list)
    for producto_id, pk, sku, activa in variantes:
        datos = productos[producto_id]
        datos.total += resumen[pk].vendible
        datos.sku = datos.sku or sku
        if activa:
            estados[producto_id].append(resumen[pk].estado)
    for producto_id, datos in productos.items():
        datos.estado = _estado_producto(estados[producto_id])
    stock_variante = {pk: resumen[pk].vendible for _, pk, _, _ in variantes}
    return productos, stock_variante


def resumir_catalogo():
    """Tarjetas del listado: total, activos, productos con stock bajo y valor del stock."""
    variantes = list(VarianteProducto.objects.values_list("pk", "precio"))
    resumen = inventario.obtener_resumen_stock([pk for pk, _ in variantes])
    valorizacion = sum((precio * resumen[pk].vendible for pk, precio in variantes), Decimal("0.00"))
    activos = list(Producto.objects.filter(activo=True).values_list("pk", flat=True))
    stock, _ = _stock_por_producto(activos)
    return ResumenCatalogo(
        total_productos=Producto.objects.count(),
        activos=len(activos),
        con_stock_bajo=sum(1 for pk in activos if stock[pk].estado != "ok"),
        valorizacion=valorizacion,
    )


def detallar_productos_panel(productos):
    productos = list(productos)
    ids = [producto.pk for producto in productos]
    stock, _ = _stock_por_producto(ids)
    imagenes = obtener_imagenes_principales(ids)
    return [
        ProductoPanelResumen(
            id=producto.pk,
            nombre=producto.nombre,
            slug=producto.slug,
            sku=stock[producto.pk].sku,
            miniatura_url=getattr(imagenes.get(producto.pk), "url", None),
            categoria_id=producto.categoria_id,
            categoria_ruta=_ruta_categoria(producto.categoria),
            precio_min=producto.precio_min,
            precio_max=producto.precio_max,
            cantidad_tamanos=producto.cantidad_tamanos,
            stock_total=stock[producto.pk].total,
            estado_stock=stock[producto.pk].estado,
            activo=producto.activo,
            es_destacado=producto.es_destacado,
        )
        for producto in productos
    ]


def _imagen_panel(imagen):
    return ImagenPanelDatos(
        id=imagen.pk,
        url=_url_imagen(imagen.imagen),
        public_id=imagen.imagen.public_id,
        texto_alternativo=imagen.texto_alternativo,
        orden=imagen.orden,
        es_principal=imagen.es_principal,
    )


def obtener_producto_panel(producto_id):
    producto = (
        Producto.objects.select_related("categoria__padre")
        .prefetch_related("variantes", "imagenes")
        .filter(pk=producto_id)
        .first()
    )
    if producto is None:
        raise NoEncontrado("El producto no existe.")
    stock, stock_variante = _stock_por_producto([producto.pk])
    return ProductoPanelDetalle(
        id=producto.pk,
        nombre=producto.nombre,
        slug=producto.slug,
        categoria_id=producto.categoria_id,
        categoria_ruta=_ruta_categoria(producto.categoria),
        descripcion=producto.descripcion,
        descripcion_corta=producto.descripcion_corta,
        es_destacado=producto.es_destacado,
        activo=producto.activo,
        disponible_desde=producto.disponible_desde,
        disponible_hasta=producto.disponible_hasta,
        fecha_creacion=producto.fecha_creacion,
        fecha_actualizacion=producto.fecha_actualizacion,
        stock_total=stock[producto.pk].total,
        variantes=tuple(
            VariantePanelDatos(
                **{campo: getattr(v, campo) for campo in CAMPOS_VARIANTE},
                id=v.pk,
                stock=stock_variante[v.pk],
            )
            for v in producto.variantes.all()
        ),
        imagenes=tuple(_imagen_panel(imagen) for imagen in producto.imagenes.all()),
    )


def _exigir_variante_activa(producto):
    if producto.activo and not producto.variantes.filter(activa=True).exists():
        raise SinVarianteActiva()


def _guardar_producto(producto, datos):
    _exigir_existe(Categoria, datos.get("categoria_id"), "categoria_id", "La categoría no existe.")
    _asignar(producto, datos, CAMPOS_PRODUCTO)
    _validar_y_guardar(producto)


@transaction.atomic
def crear_producto(datos, variantes, usuario_id, ip=None):
    """Crea el producto con sus variantes; si va activo, al menos una debe estar activa."""
    producto = Producto()
    _guardar_producto(producto, datos)
    creadas = []
    for orden, variante in enumerate(variantes):
        try:
            creadas.append(_crear_variante(producto, {"orden": orden, **variante}))
        except DatosCatalogoInvalidos as error:
            # El índice dice qué fila del formulario falló.
            campos = {f"variantes.{orden}.{campo}": m for campo, m in error.campos.items()}
            raise DatosCatalogoInvalidos(campos) from error
    _exigir_variante_activa(producto)
    _auditar(
        auditoria.Accion.CREAR,
        "producto",
        producto.pk,
        f"Producto creado: {producto.nombre}",
        usuario_id,
        ip,
        despues={
            **_instantanea(producto, CAMPOS_PRODUCTO),
            "variantes": [_instantanea(v, CAMPOS_VARIANTE) for v in creadas],
        },
    )
    return obtener_producto_panel(producto.pk)


@transaction.atomic
def editar_producto(producto_id, datos, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    antes = _instantanea(producto, CAMPOS_PRODUCTO)
    _guardar_producto(producto, datos)
    _exigir_variante_activa(producto)
    _auditar_edicion(
        "producto",
        producto,
        CAMPOS_PRODUCTO,
        antes,
        "activo",
        f"Producto editado: {producto.nombre}",
        usuario_id,
        ip,
    )
    return obtener_producto_panel(producto.pk)


# Variantes


def _normalizar_sku(datos):
    if "sku" in datos:
        datos = {**datos, "sku": (datos["sku"] or "").strip().upper()}
    return datos


def _crear_variante(producto, datos):
    variante = VarianteProducto(producto=producto)
    _asignar(variante, _normalizar_sku(datos), CAMPOS_VARIANTE)
    _validar_y_guardar(variante)
    inventario.crear_stock_inicial(variante.pk)
    return variante


def _variante_del_producto(producto, variante_id):
    variante = producto.variantes.filter(pk=variante_id).first()
    if variante is None:
        raise NoEncontrado("La variante no existe en este producto.")
    return variante


@transaction.atomic
def crear_variante(producto_id, datos, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    if "orden" not in datos:
        ultimo = producto.variantes.aggregate(maximo=Max("orden"))["maximo"]
        datos = {**datos, "orden": 0 if ultimo is None else ultimo + 1}
    variante = _crear_variante(producto, datos)
    _exigir_variante_activa(producto)
    _auditar(
        auditoria.Accion.CREAR,
        "variante",
        variante.pk,
        f"Variante creada: {producto.nombre} · {variante.nombre}",
        usuario_id,
        ip,
        despues=_instantanea(variante, CAMPOS_VARIANTE),
    )
    return obtener_producto_panel(producto.pk)


@transaction.atomic
def editar_variante(producto_id, variante_id, datos, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    variante = _variante_del_producto(producto, variante_id)
    antes = _instantanea(variante, CAMPOS_VARIANTE)
    _asignar(variante, _normalizar_sku(datos), CAMPOS_VARIANTE)
    _validar_y_guardar(variante)
    _exigir_variante_activa(producto)
    _auditar_edicion(
        "variante",
        variante,
        CAMPOS_VARIANTE,
        antes,
        "activa",
        f"Variante editada: {producto.nombre} · {variante.nombre}",
        usuario_id,
        ip,
    )
    return obtener_producto_panel(producto.pk)


def _reordenar(queryset, ids, tipo, producto, usuario_id, ip):
    actuales = list(queryset.order_by("orden", "id").values_list("pk", flat=True))
    if len(ids) != len(set(ids)) or set(ids) != set(actuales):
        raise OrdenInvalido()
    for orden, pk in enumerate(ids):
        queryset.filter(pk=pk).update(orden=orden)
    if ids != actuales:
        _auditar(
            auditoria.Accion.REORDENAR,
            tipo,
            producto.pk,
            f"Orden de {tipo}s de {producto.nombre}",
            usuario_id,
            ip,
            antes={"orden": actuales},
            despues={"orden": list(ids)},
        )


@transaction.atomic
def reordenar_variantes(producto_id, ids, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    _reordenar(producto.variantes.all(), ids, "variante", producto, usuario_id, ip)
    return obtener_producto_panel(producto.pk)


# Imágenes


def _imagen_del_producto(producto, imagen_id):
    imagen = producto.imagenes.filter(pk=imagen_id).first()
    if imagen is None:
        raise NoEncontrado("La imagen no existe en este producto.")
    return imagen


def _borrar_de_cloudinary(public_id):
    try:
        cloudinary.uploader.destroy(public_id, invalidate=True, resource_type="image")
    except (cloudinary.exceptions.Error, OSError) as error:
        logger.warning("No se pudo borrar %s de Cloudinary: %s", public_id, error)


def public_id_en_uso(public_id):
    """True si alguna imagen de producto o de categoría usa ese archivo de Cloudinary."""
    for modelo in (ImagenProducto, Categoria):
        for recurso in modelo.objects.filter(imagen__contains=public_id).values_list(
            "imagen", flat=True
        ):
            if recurso and recurso.public_id == public_id:
                return True
    return False


def _subir(archivo):
    try:
        validar_archivo_imagen(archivo)
    except ValidationError as error:
        raise ImagenInvalida(error.messages[0]) from error
    try:
        return cloudinary.uploader.upload_resource(
            archivo, folder=CARPETA_PRODUCTOS, resource_type="image"
        )
    except (cloudinary.exceptions.Error, OSError) as error:
        logger.warning("Falló la subida a Cloudinary: %s", error)
        raise ErrorAlSubirImagen() from error


def subir_imagen(producto_id, archivo, texto_alternativo, usuario_id, ip=None, es_principal=False):
    if not Producto.objects.filter(pk=producto_id).exists():
        raise NoEncontrado("El producto no existe.")
    # Se sube fuera de la transacción para no bloquear el producto mientras tanto.
    recurso = _subir(archivo)
    try:
        with transaction.atomic():
            producto = _bloquear_producto(producto_id)
            ultimo = producto.imagenes.aggregate(maximo=Max("orden"))["maximo"]
            imagen = ImagenProducto(
                producto=producto,
                imagen=recurso,
                texto_alternativo=(texto_alternativo or "").strip(),
                orden=0 if ultimo is None else ultimo + 1,
                es_principal=es_principal or ultimo is None,
            )
            _validar_y_guardar(imagen)
            _auditar(
                auditoria.Accion.CREAR,
                "imagen",
                imagen.pk,
                f"Imagen subida a {producto.nombre}",
                usuario_id,
                ip,
                despues=_instantanea(imagen, CAMPOS_IMAGEN),
            )
    except Exception:
        _borrar_de_cloudinary(recurso.public_id)
        raise
    return obtener_producto_panel(producto_id)


@transaction.atomic
def editar_imagen(producto_id, imagen_id, datos, usuario_id, ip=None):
    """Cambia el texto alternativo o la marca como principal (no se puede desmarcar)."""
    producto = _bloquear_producto(producto_id)
    imagen = _imagen_del_producto(producto, imagen_id)
    antes = _instantanea(imagen, CAMPOS_IMAGEN)
    if "texto_alternativo" in datos:
        imagen.texto_alternativo = (datos["texto_alternativo"] or "").strip()
    if datos.get("es_principal"):
        imagen.es_principal = True
    _validar_y_guardar(imagen)
    _auditar_edicion(
        "imagen",
        imagen,
        CAMPOS_IMAGEN,
        antes,
        None,
        f"Imagen editada en {producto.nombre}",
        usuario_id,
        ip,
    )
    return obtener_producto_panel(producto.pk)


@transaction.atomic
def reordenar_imagenes(producto_id, ids, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    _reordenar(producto.imagenes.all(), ids, "imagen", producto, usuario_id, ip)
    return obtener_producto_panel(producto.pk)


@transaction.atomic
def eliminar_imagen(producto_id, imagen_id, usuario_id, ip=None):
    producto = _bloquear_producto(producto_id)
    imagen = _imagen_del_producto(producto, imagen_id)
    antes = _instantanea(imagen, CAMPOS_IMAGEN)
    public_id = imagen.imagen.public_id
    imagen.delete()
    if antes["es_principal"]:
        siguiente = producto.imagenes.order_by("orden", "id").first()
        if siguiente:
            siguiente.es_principal = True
            siguiente.save(update_fields=["es_principal"])
    # Las imágenes base se comparten entre productos y las usa la carga de datos de prueba.
    es_base = public_id.startswith(f"{CARPETA_IMAGENES_BASE}/")
    if not es_base and not public_id_en_uso(public_id):
        transaction.on_commit(lambda: _borrar_de_cloudinary(public_id))
    _auditar(
        auditoria.Accion.ELIMINAR,
        "imagen",
        imagen_id,
        f"Imagen eliminada de {producto.nombre}",
        usuario_id,
        ip,
        antes=antes,
    )
    return obtener_producto_panel(producto.pk)
