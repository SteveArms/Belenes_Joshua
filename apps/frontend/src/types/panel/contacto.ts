import type { AsuntoContacto } from "../contacto";
import type { PaginaPanel } from "./comun";

export type EstadoMensaje = "nuevo" | "en_atencion" | "respondido" | "archivado";

export interface MensajeEnLista {
  id: number;
  nombre: string;
  email: string;
  asunto: AsuntoContacto;
  asunto_nombre: string;
  /** Inicio del mensaje en una sola línea. */
  extracto: string;
  estado: EstadoMensaje;
  estado_nombre: string;
  fecha_creacion: string;
}

export interface MensajeDetalle extends MensajeEnLista {
  telefono: string;
  mensaje: string;
  nota_interna: string;
  /** Cuenta de la tienda del remitente, si escribió con sesión iniciada. */
  usuario_id: number | null;
  /** Email de quien cambió el estado por última vez. */
  atendido_por: string | null;
  fecha_actualizacion: string;
  /** null si no dejó un celular válido. */
  enlace_whatsapp: string | null;
}

export type ConteosMensajes = Record<EstadoMensaje | "todos", number>;

export interface ListadoMensajes extends PaginaPanel<MensajeEnLista> {
  /** Con la misma búsqueda y asunto, sin el filtro de estado. */
  conteos: ConteosMensajes;
}

export interface FiltrosMensajes {
  estado?: EstadoMensaje;
  asunto?: AsuntoContacto;
  q?: string;
  pagina?: number;
}

export interface DatosEstadoMensaje {
  estado: EstadoMensaje;
  nota_interna?: string;
}

export interface ResumenMensajes {
  nuevos: number;
}
