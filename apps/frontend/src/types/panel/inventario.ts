export type EstadoStock = "agotado" | "stock_bajo" | "ok";

/** Valores de ?estado= en el listado. */
export type FiltroEstadoStock = "agotado" | "bajo" | "ok";

export interface StockPanel {
  variante_id: number;
  producto: string | null;
  tamano: string | null;
  sku: string | null;
  imagen_url: string | null;
  disponible: number;
  reservado: number;
  vendible: number;
  /** Mínimo: por debajo o igual se considera stock bajo. */
  umbral_stock_bajo: number;
  estado: EstadoStock;
}

export interface FiltrosInventario {
  estado?: FiltroEstadoStock;
  q?: string;
  pagina?: number;
}

export interface ResumenInventario {
  total_variantes: number;
  agotados: number;
  stock_bajo: number;
}

/** Respuesta de entradas y ajustes. */
export interface StockActualizado {
  variante_id: number;
  disponible: number;
  reservada: number;
  vendible: number;
}

export interface DatosEntrada {
  variante_id: number;
  cantidad: number;
  motivo: string;
}

export interface DatosAjuste {
  variante_id: number;
  nueva_cantidad: number;
  motivo: string;
}

export type TipoMovimiento =
  | "entrada"
  | "venta"
  | "ajuste_positivo"
  | "ajuste_negativo"
  | "reserva"
  | "liberacion_reserva"
  | "devolucion";

export interface Movimiento {
  id: number;
  variante_id: number;
  tipo: TipoMovimiento;
  cantidad: number;
  stock_resultante: number;
  motivo: string;
  referencia: string;
  usuario_id: number | null;
  fecha: string;
}

export interface FiltrosMovimientos {
  variante?: number;
  tipo?: TipoMovimiento;
  /** Fechas YYYY-MM-DD. */
  desde?: string;
  hasta?: string;
  pagina?: number;
}
