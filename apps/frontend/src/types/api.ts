/** Cuerpo de error común de la API (ver AGENTS.md, sección 5). */
export interface RespuestaError {
  error: string;
  detalle: string;
  /** Solo en errores de validación ("datos_invalidos"): mensajes por campo. */
  campos?: Record<string, string[]>;
  /** En "stock_insuficiente" y "cantidad_invalida" del carrito: lo máximo que se admite. */
  cantidad_maxima?: number;
}

/** GET /api/health/ */
export interface RespuestaSalud {
  estado: "ok";
}

/** Resultado de una lectura pública que no lanza: los Server Components deciden qué mostrar. */
export type ResultadoApi<T> =
  | { ok: true; datos: T }
  | { ok: false; error: string; estadoHttp: number };
