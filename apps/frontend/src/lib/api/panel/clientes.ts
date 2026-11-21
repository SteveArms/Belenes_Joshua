import type { ClienteDetalle, FiltrosClientes, ListadoClientes } from "@/types/panel";

import { api } from "../cliente";
import { construirConsulta } from "./consulta";

export function listarClientes(filtros: FiltrosClientes = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<ListadoClientes>(`panel/clientes/${construirConsulta(filtros)}`, opciones);
}

export function obtenerCliente(id: number, opciones?: { signal?: AbortSignal }) {
  return api.get<ClienteDetalle>(`panel/clientes/${id}/`, opciones);
}
