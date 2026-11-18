/** GET /api/catalogo/categorias/?destacadas=true (lista plana: principales o subcategorías). */
export interface Categoria {
  id: number;
  nombre: string;
  slug: string;
  descripcion: string;
  /** URL absoluta, o null si la categoría no tiene imagen. */
  imagen: string | null;
}

/** GET /api/catalogo/categorias/: principales con sus subcategorías anidadas. */
export interface CategoriaArbol extends Categoria {
  subcategorias: Categoria[];
}

/** GET /api/catalogo/tamanos/ */
export interface Tamano {
  nombre: string;
  /** Valor del filtro y del parámetro `?tamano=` (p. ej. "nro-1"). */
  slug: string;
}

export interface ImagenProducto {
  url: string;
  texto_alternativo: string;
}

export interface CategoriaProducto {
  nombre: string;
  slug: string;
  padre: Pick<Categoria, "nombre" | "slug"> | null;
}

/** Tarjetas de producto: listados, destacados y relacionados. */
export interface ProductoResumen {
  id: number;
  nombre: string;
  slug: string;
  /** Decimal en texto ("29.90"): se muestra con formatearPrecio, nunca se opera con él. */
  precio_desde: string;
  /** Solo cuando el producto tiene un único tamaño; si no, null. */
  precio_anterior: string | null;
  /** El mayor descuento entre sus variantes activas. */
  porcentaje_descuento: number | null;
  tiene_varios_tamanos: boolean;
  /** Id de la variante si el producto tiene un solo tamaño; con varios, null. */
  variante_unica_id: number | null;
  imagen_principal: ImagenProducto | null;
  categoria: CategoriaProducto;
}

export interface Variante {
  /** Es el id que usarán el carrito y los pedidos. */
  id: number;
  nombre: string;
  slug: string;
  sku: string;
  precio: string;
  precio_anterior: string | null;
  porcentaje_descuento: number | null;
  alto_cm: string | null;
  ancho_cm: string | null;
}

/** GET /api/catalogo/productos/<slug>/ */
export interface ProductoDetalle extends ProductoResumen {
  descripcion: string;
  descripcion_corta: string;
  imagenes: ImagenProducto[];
  /** Variantes activas, ya ordenadas. Siempre hay al menos una. */
  variantes: Variante[];
}

/** Listados paginados, p. ej. GET /api/catalogo/productos/ (12 por página). */
export interface RespuestaPaginada<T> {
  count: number;
  total_paginas: number;
  pagina: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export type OrdenProductos = "recientes" | "precio_asc" | "precio_desc" | "nombre";

/** Query params de GET /api/catalogo/productos/. Los precios van como texto decimal. */
export interface FiltrosProductos {
  categoria?: string;
  tamano?: string;
  precioMin?: string;
  precioMax?: string;
  busqueda?: string;
  conDescuento?: boolean;
  orden?: OrdenProductos;
  pagina?: number;
}
