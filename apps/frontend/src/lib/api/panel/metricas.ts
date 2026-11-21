import type { Metricas } from "@/types/panel";

import { api } from "../cliente";

export function obtenerMetricas(opciones?: { signal?: AbortSignal }) {
  return api.get<Metricas>("panel/metricas/", opciones);
}
