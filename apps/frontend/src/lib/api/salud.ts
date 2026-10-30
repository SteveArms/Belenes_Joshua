import type { RespuestaSalud } from "@/types/api";

import { api } from "./cliente";

/** Comprueba que la API y su base de datos responden. */
export function obtenerSalud(opciones?: { signal?: AbortSignal }) {
  return api.get<RespuestaSalud>("health/", opciones);
}
