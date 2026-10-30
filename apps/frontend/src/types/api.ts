/** Cuerpo de error común de la API (ver AGENTS.md, sección 5). */
export interface RespuestaError {
  error: string;
  detalle: string;
}

/** GET /api/health/ */
export interface RespuestaSalud {
  estado: "ok";
}
