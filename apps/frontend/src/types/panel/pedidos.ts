import type { Monto, PaginaPanel } from "./comun";

export type EstadoPedido =
  | "pendiente"
  | "confirmado"
  | "pagado"
  | "listo_para_recojo"
  | "enviado"
  | "entregado"
  | "cancelado"
  | "vencido";

export type MetodoEntrega = "recojo_local" | "envio_domicilio";

export interface PedidoEnLista {
  codigo: string;
  nombre_completo: string;
  telefono: string;
  estado: EstadoPedido;
  estado_nombre: string;
  metodo_entrega: MetodoEntrega;
  metodo_entrega_nombre: string;
  total: Monto;
  fecha_creacion: string;
  expira_en: string | null;
}

/** Cantidad de pedidos por estado y en total, con la misma búsqueda del listado. */
export type ConteosPedidos = Record<EstadoPedido | "todos", number>;

export interface ListadoPedidos extends PaginaPanel<PedidoEnLista> {
  conteos: ConteosPedidos;
}

export interface FiltrosPedidos {
  estado?: EstadoPedido;
  q?: string;
  pagina?: number;
}

export interface LineaPedidoPanel {
  variante_id: number;
  imagen_url: string;
  nombre_producto: string;
  tamano: string;
  sku: string;
  cantidad: number;
  precio_unitario: Monto;
  subtotal: Monto;
}

export interface CambioDeEstado {
  fecha: string;
  estado_anterior: EstadoPedido | "";
  estado_nuevo: EstadoPedido;
  estado_nuevo_nombre: string;
  comentario: string;
  /** Email del personal; null si lo hizo el cliente o el sistema. */
  cambiado_por: string | null;
}

export interface TransicionPermitida {
  estado: EstadoPedido;
  nombre: string;
  requiere_motivo: boolean;
}

export interface PedidoPanel {
  codigo: string;
  estado: EstadoPedido;
  estado_nombre: string;
  fecha_creacion: string;
  expira_en: string | null;
  motivo_cancelacion: string;
  nombre_completo: string;
  telefono: string;
  email: string;
  notas: string;
  usuario_id: number | null;
  metodo_entrega: MetodoEntrega;
  metodo_entrega_nombre: string;
  /** Dirección completa o "Recojo en el local". */
  entrega: string;
  direccion: string;
  distrito: string;
  referencia: string;
  lineas: LineaPedidoPanel[];
  subtotal: Monto;
  costo_envio: Monto;
  total: Monto;
  historial: CambioDeEstado[];
  /** Chat de WhatsApp con el cliente. */
  enlace_whatsapp: string;
  transiciones_permitidas: TransicionPermitida[];
}

export interface DatosCambioEstado {
  estado: EstadoPedido;
  /** Obligatorio al cancelar un pedido que ya no está pendiente. */
  motivo?: string;
}
