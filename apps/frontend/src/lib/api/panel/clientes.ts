import type { Cliente, ClienteDetalle, FiltrosClientes, PaginaPanel } from "@/types/panel";

import { api } from "../cliente";
import { construirConsulta } from "./consulta";

export function listarClientes(filtros: FiltrosClientes = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<PaginaPanel<Cliente>>(`panel/clientes/${construirConsulta(filtros)}`, opciones);
}

export function obtenerCliente(id: number, opciones?: { signal?: AbortSignal }) {
  return api.get<ClienteDetalle>(`panel/clientes/${id}/`, opciones);
}
