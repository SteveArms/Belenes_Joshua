import type {
  DatosCambioEstado,
  FiltrosPedidos,
  ListadoPedidos,
  PedidoPanel,
} from "@/types/panel";

import { api } from "../cliente";
import { construirConsulta } from "./consulta";

const ruta = (codigo: string) => `panel/pedidos/${encodeURIComponent(codigo)}/`;

export function listarPedidos(filtros: FiltrosPedidos = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<ListadoPedidos>(`panel/pedidos/${construirConsulta(filtros)}`, opciones);
}

export function obtenerPedido(codigo: string, opciones?: { signal?: AbortSignal }) {
  return api.get<PedidoPanel>(ruta(codigo), opciones);
}

/** Devuelve el pedido actualizado, con su historial y las nuevas transiciones. */
export function cambiarEstado(codigo: string, datos: DatosCambioEstado) {
  return api.post<PedidoPanel>(`${ruta(codigo)}estado/`, datos);
}
