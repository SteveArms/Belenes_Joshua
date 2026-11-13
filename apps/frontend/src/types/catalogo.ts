/** GET /api/catalogo/categorias/destacadas/ */
export interface Categoria {
  id: number;
  nombre: string;
  slug: string;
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
