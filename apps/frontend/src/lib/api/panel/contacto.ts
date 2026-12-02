import type {
  DatosEstadoMensaje,
  FiltrosMensajes,
  ListadoMensajes,
  MensajeDetalle,
  ResumenMensajes,
} from "@/types/panel";

import { api } from "../cliente";
import { construirConsulta } from "./consulta";

const ruta = (id: number) => `panel/contacto/${id}/`;

export function listarMensajes(filtros: FiltrosMensajes = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<ListadoMensajes>(`panel/contacto/${construirConsulta(filtros)}`, opciones);
}

export function obtenerMensaje(id: number, opciones?: { signal?: AbortSignal }) {
  return api.get<MensajeDetalle>(ruta(id), opciones);
}

/** Si el mensaje era nuevo, el backend lo pasa a "en atención". */
export function abrirMensaje(id: number) {
  return api.post<MensajeDetalle>(`${ruta(id)}abrir/`);
}

export function cambiarEstado(id: number, datos: DatosEstadoMensaje) {
  return api.post<MensajeDetalle>(`${ruta(id)}estado/`, datos);
}

export function obtenerResumen(opciones?: { signal?: AbortSignal }) {
  return api.get<ResumenMensajes>("panel/contacto/resumen/", opciones);
}
