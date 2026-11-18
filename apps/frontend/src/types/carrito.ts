import type { ImagenProducto } from "./catalogo";

/** Avisos por ítem. Todos bloquean el checkout salvo "precio_cambio", que solo informa. */
export type AvisoItemCarrito =
  | "precio_cambio"
  | "stock_insuficiente"
  | "sin_stock"
  | "variante_no_disponible";

export interface ItemCarrito {
  id: number;
  variante_id: number;
  producto_nombre: string;
  producto_slug: string;
  /** Tamaño, p. ej. "Nro 1" o "Único". */
  variante_nombre: string;
  /** Para abrir el detalle con este tamaño elegido (?tamano=). */
  variante_slug: string;
  imagen: ImagenProducto | null;
  /** null si la variante ya no está a la venta. */
  precio_actual: string | null;
  precio_al_agregar: string;
  cantidad: number;
  subtotal: string;
  avisos: AvisoItemCarrito[];
  /** Lo máximo que se puede tener de esta variante en el carrito (0 si no hay stock). */
  cantidad_maxima: number;
}

/** GET /api/carrito/ y respuesta de todas las escrituras. Los importes vienen del backend. */
export interface ResumenCarrito {
  items: ItemCarrito[];
  total_unidades: number;
  subtotal: string;
  /** false si algún ítem no tiene stock suficiente o ya no está a la venta. */
  puede_continuar: boolean;
}
