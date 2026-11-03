/** Cuerpo de error común de la API (ver AGENTS.md, sección 5). */
export interface RespuestaError {
  error: string;
  detalle: string;
  /** Solo en errores de validación ("datos_invalidos"): mensajes por campo. */
  campos?: Record<string, string[]>;
}

/** GET /api/health/ */
export interface RespuestaSalud {
  estado: "ok";
}
