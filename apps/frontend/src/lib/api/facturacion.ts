import type {
  Cotizacion,
  DatosPedido,
  PaginaPedidos,
  Pedido,
  PedidoCreado,
} from "@/types/facturacion";

import { api, ErrorApi } from "./cliente";
import { asegurarCsrf } from "./usuarios";

const RUTA = "facturacion/";

export function obtenerCotizacion(opciones?: { signal?: AbortSignal }) {
  return api.get<Cotizacion>(`${RUTA}cotizacion/`, { redirigirAlLogin: false, ...opciones });
}

export async function crearPedido(datos: DatosPedido) {
  await asegurarCsrf();
  return api.post<PedidoCreado>(`${RUTA}pedidos/`, datos);
}

/** Pedido con su token de acceso; null si no existe o el token no coincide. */
export async function obtenerPedidoPorToken(codigo: string, token: string) {
  try {
    return await api.get<Pedido>(
      `${RUTA}pedidos/${encodeURIComponent(codigo)}/?t=${encodeURIComponent(token)}`,
      { renovarSesion: false, redirigirAlLogin: false, cache: "no-store" },
    );
  } catch (error) {
    if (error instanceof ErrorApi && error.estadoHttp === 404) return null;
    throw error;
  }
}

export function listarMisPedidos(opciones?: { signal?: AbortSignal }) {
  return api.get<PaginaPedidos>(`${RUTA}mis-pedidos/`, opciones);
}

export function obtenerMiPedido(codigo: string, opciones?: { signal?: AbortSignal }) {
  return api.get<Pedido>(`${RUTA}mis-pedidos/${encodeURIComponent(codigo)}/`, opciones);
}
