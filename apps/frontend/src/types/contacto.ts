export type AsuntoContacto = "consulta_producto" | "pedido" | "envios" | "otro";

/** POST /api/contacto/mensajes/ */
export interface DatosMensajeContacto {
  nombre: string;
  email: string;
  telefono: string;
  asunto: AsuntoContacto;
  mensaje: string;
  /** Campo trampa: las personas lo dejan vacío. */
  sitio_web: string;
}

export interface RespuestaMensajeContacto {
  detalle: string;
}
