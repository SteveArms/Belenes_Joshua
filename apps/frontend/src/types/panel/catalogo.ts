import type { Monto } from "./comun";

export interface SubcategoriaPanel {
  id: number;
  nombre: string;
  slug: string;
  padre_id: number | null;
  descripcion: string;
  orden: number;
  es_destacada: boolean;
  activa: boolean;
  cantidad_productos: number;
}

export interface CategoriaPanel extends SubcategoriaPanel {
  subcategorias: SubcategoriaPanel[];
}

export interface DatosCategoria {
  nombre: string;
  padre_id?: number | null;
  descripcion?: string;
  orden?: number;
  es_destacada?: boolean;
  activa?: boolean;
}

export type OrdenProductos = "recientes" | "antiguos" | "nombre" | "-nombre" | "precio" | "-precio";

export interface FiltrosProductos {
  q?: string;
  categoria?: number;
  activo?: boolean;
  destacado?: boolean;
  sin_stock?: boolean;
  orden?: OrdenProductos;
  pagina?: number;
}

export type EstadoStockProducto = "ok" | "stock_bajo" | "agotado";

/** GET /panel/catalogo/productos/resumen/ */
export interface ResumenCatalogo {
  total_productos: number;
  activos: number;
  con_stock_bajo: number;
  /** Precio por unidades vendibles de todas las variantes. */
  valorizacion: Monto;
}

export interface ProductoEnLista {
  id: number;
  nombre: string;
  slug: string;
  /** SKU de la primera variante. */
  sku: string | null;
  miniatura_url: string | null;
  categoria_id: number;
  /** P. ej. "Complementos › Casas para villa". */
  categoria_ruta: string;
  precio_min: Monto | null;
  precio_max: Monto | null;
  cantidad_tamanos: number;
  stock_total: number;
  estado_stock: EstadoStockProducto;
  activo: boolean;
  es_destacado: boolean;
}

export interface VariantePanel {
  id: number;
  nombre: string;
  sku: string;
  precio: Monto;
  precio_anterior: Monto | null;
  alto_cm: string | null;
  ancho_cm: string | null;
  orden: number;
  activa: boolean;
  stock: number;
}

export interface ImagenPanel {
  id: number;
  url: string;
  public_id: string;
  texto_alternativo: string;
  orden: number;
  es_principal: boolean;
}

export interface ProductoPanel {
  id: number;
  nombre: string;
  slug: string;
  categoria_id: number;
  categoria_ruta: string;
  descripcion: string;
  descripcion_corta: string;
  es_destacado: boolean;
  activo: boolean;
  disponible_desde: string | null;
  disponible_hasta: string | null;
  fecha_creacion: string;
  fecha_actualizacion: string;
  stock_total: number;
  variantes: VariantePanel[];
  imagenes: ImagenPanel[];
}

export interface DatosVariante {
  nombre: string;
  /** Vacío: el backend lo genera. */
  sku?: string;
  precio: Monto;
  precio_anterior?: Monto | null;
  alto_cm?: string | null;
  ancho_cm?: string | null;
  orden?: number;
  activa?: boolean;
}

export interface DatosProducto {
  nombre: string;
  /** Vacío: se genera del nombre. */
  slug?: string;
  categoria_id: number;
  descripcion?: string;
  descripcion_corta?: string;
  es_destacado?: boolean;
  activo?: boolean;
  disponible_desde?: string | null;
  disponible_hasta?: string | null;
}

export interface DatosNuevoProducto extends DatosProducto {
  variantes?: DatosVariante[];
}

export interface DatosImagen {
  texto_alternativo?: string;
  /** Solo marca como principal; para cambiarla, marca otra. */
  es_principal?: true;
}
