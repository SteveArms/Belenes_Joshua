import type { Cotizacion, DatosPedido, PedidoCreado } from "@/types/facturacion";

import { api } from "./cliente";
import { asegurarCsrf } from "./usuarios";

const RUTA = "facturacion/";

export function obtenerCotizacion(opciones?: { signal?: AbortSignal }) {
  return api.get<Cotizacion>(`${RUTA}cotizacion/`, { redirigirAlLogin: false, ...opciones });
}

export async function crearPedido(datos: DatosPedido) {
  await asegurarCsrf();
  return api.post<PedidoCreado>(`${RUTA}pedidos/`, datos);
}
