export type EstadoStock = "disponible" | "pocas_unidades" | "agotado";

/** GET /api/inventario/disponibilidad/variantes/?ids= */
export interface DisponibilidadVariante {
  variante_id: number;
  estado: EstadoStock;
  /** Lo máximo que se puede comprar, con tope de 10: no es el stock exacto. */
  cantidad_maxima: number;
}

/** GET /api/inventario/disponibilidad/productos/?ids= */
export interface DisponibilidadProducto {
  producto_id: number;
  agotado: boolean;
}
