export type MetodoEntrega = "recojo_local" | "envio_domicilio";

export type EstadoPedido =
  | "pendiente"
  | "confirmado"
  | "pagado"
  | "listo_para_recojo"
  | "enviado"
  | "entregado"
  | "cancelado"
  | "vencido";

/** GET /api/facturacion/configuracion/ */
export interface ConfiguracionTienda {
  costo_envio_domicilio: string;
  direccion_local: string;
  horario_atencion: string;
  referencia_local: string;
  horas_reserva: number;
  /** Formato internacional sin "+" (51987654321). */
  numero_whatsapp: string;
  telefono_contacto: string;
  email_contacto: string;
  url_facebook: string;
  url_instagram: string;
  url_tiktok: string;
  /** Enlace de "Insertar un mapa" de Google Maps. */
  url_mapa_embed: string;
  /** Enlace de "Compartir > Copiar enlace" de Google Maps. */
  url_google_maps: string;
}

export interface CostoEntrega {
  costo_envio: string;
  total: string;
}

/** GET /api/facturacion/cotizacion/: importes calculados por el backend para el carrito actual. */
export interface Cotizacion {
  subtotal: string;
  entregas: Record<MetodoEntrega, CostoEntrega>;
}

/** POST /api/facturacion/pedidos/ */
export interface DatosPedido {
  nombre_completo: string;
  telefono: string;
  email: string;
  notas: string;
  metodo_entrega: MetodoEntrega;
  direccion: string;
  distrito: string;
  referencia: string;
}

export interface LineaPedido {
  variante_id: number;
  nombre_producto: string;
  nombre_variante: string;
  sku: string;
  imagen_url: string;
  precio_unitario: string;
  cantidad: number;
  subtotal: string;
}

export interface Pedido {
  codigo: string;
  estado: EstadoPedido;
  estado_nombre: string;
  metodo_entrega: MetodoEntrega;
  metodo_entrega_nombre: string;
  total: string;
  fecha_creacion: string;
  nombre_completo: string;
  telefono: string;
  email: string;
  notas: string;
  direccion: string;
  distrito: string;
  referencia: string;
  lineas: LineaPedido[];
  subtotal: string;
  costo_envio: string;
  expira_en: string | null;
  motivo_cancelacion: string;
  /** null si la tienda aún no configuró su número de WhatsApp. */
  enlace_whatsapp: string | null;
}

/** Respuesta de POST /api/facturacion/pedidos/: el token permite ver el pedido sin sesión. */
export interface PedidoCreado extends Pedido {
  token_acceso: string;
}

/** Elemento de GET /api/facturacion/mis-pedidos/. */
export interface PedidoEnLista {
  codigo: string;
  estado: EstadoPedido;
  estado_nombre: string;
  metodo_entrega: MetodoEntrega;
  metodo_entrega_nombre: string;
  total: string;
  fecha_creacion: string;
  /** Solo en los pendientes. */
  enlace_whatsapp: string | null;
}

export interface PaginaPedidos {
  count: number;
  next: string | null;
  previous: string | null;
  results: PedidoEnLista[];
}
