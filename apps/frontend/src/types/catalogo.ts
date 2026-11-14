/** GET /api/catalogo/categorias/ */
export interface Categoria {
  id: number;
  nombre: string;
  slug: string;
  descripcion: string;
  /** URL absoluta, o null si la categoría no tiene imagen. */
  imagen: string | null;
}

export interface ImagenProducto {
  url: string;
  texto_alternativo: string;
}

/** GET /api/catalogo/productos/destacados/ */
export interface ProductoResumen {
  id: number;
  nombre: string;
  slug: string;
  /** Decimal en texto ("29.90"): se muestra con formatearPrecio, nunca se opera con él. */
  precio: string;
  precio_anterior: string | null;
  porcentaje_descuento: number | null;
  imagen_principal: ImagenProducto | null;
  categoria: Pick<Categoria, "nombre" | "slug">;
}

/** GET /api/catalogo/productos/<slug>/ */
export interface ProductoDetalle extends ProductoResumen {
  descripcion: string;
  imagenes: ImagenProducto[];
}

/** GET /api/catalogo/productos/ (12 por página) */
export interface PaginaProductos {
  count: number;
  total_paginas: number;
  pagina: number;
  next: string | null;
  previous: string | null;
  results: ProductoResumen[];
}

export type OrdenProductos = "recientes" | "precio_asc" | "precio_desc" | "nombre";
