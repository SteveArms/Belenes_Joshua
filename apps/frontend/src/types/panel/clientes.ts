import type { Monto } from "./comun";
import type { EstadoPedido } from "./pedidos";

export interface Cliente {
  id: number;
  nombre: string;
  iniciales: string;
  email: string;
  telefono: string;
  fecha_registro: string;
}

export interface DireccionCliente {
  nombre_destinatario: string;
  direccion: string;
  ciudad: string;
  departamento: string;
  referencia: string;
  telefono: string;
}

export interface PedidoDeCliente {
  codigo: string;
  estado: EstadoPedido;
  estado_nombre: string;
  total: Monto;
  fecha_creacion: string;
}

export interface ClienteDetalle extends Cliente {
  direccion_principal: DireccionCliente | null;
  /** Suma de los pedidos ya cobrados. */
  total_gastado: Monto;
  cantidad_pedidos: number;
  pedidos: PedidoDeCliente[];
}

export interface FiltrosClientes {
  q?: string;
  pagina?: number;
}
