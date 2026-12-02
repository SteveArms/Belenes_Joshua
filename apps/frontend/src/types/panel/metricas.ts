import type { Monto } from "./comun";

export interface MetricaPedidos {
  pendientes: number;
  /** Pendientes que vencen en menos de `horas_urgente` horas. */
  urgentes: number;
  horas_urgente: number;
}

export interface PuntoSerie {
  /** YYYY-MM-DD en hora de Lima. */
  fecha: string;
  total: Monto;
  promedio_movil: Monto;
}

export interface SerieVentas {
  dias: number;
  desde: string;
  hasta: string;
  total: Monto;
  /** Días que promedia el promedio móvil. */
  ventana_promedio: number;
  puntos: PuntoSerie[];
}

export interface MetricaVentas {
  hoy: Monto;
  ayer: Monto;
  /** null si ayer no hubo ventas. */
  variacion_porcentaje: number | null;
  mes: Monto;
  meta_mensual: Monto | null;
  /** null si no hay meta. */
  porcentaje_meta: number | null;
  serie_30_dias: SerieVentas;
  serie_7_dias: SerieVentas;
}

export interface VarianteStockBajo {
  variante_id: number;
  producto: string | null;
  tamano: string | null;
  restantes: number;
  minimo: number;
}

export interface MetricaInventario {
  stock_bajo: number;
  variantes: VarianteStockBajo[];
}

export interface MetricaContacto {
  nuevos: number;
}

/** GET /panel/metricas/: cada bloque es null si el usuario no tiene su capacidad. */
export interface Metricas {
  pedidos: MetricaPedidos | null;
  ventas: MetricaVentas | null;
  inventario: MetricaInventario | null;
  contacto: MetricaContacto | null;
}
