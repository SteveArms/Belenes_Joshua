import type { RespuestaError } from "@/types/api";

/**
 * Cliente HTTP centralizado para la API de Django.
 * Todos los accesos al backend deben pasar por aquí, nunca con `fetch` suelto en componentes.
 */

// Next.js sustituye esta referencia en tiempo de build; debe leerse de forma literal.
const URL_BASE = process.env.NEXT_PUBLIC_API_URL;

/** Error lanzado por el cliente con el formato { error, detalle } de la API. */
export class ErrorApi extends Error {
  constructor(
    /** Código legible por máquina, p. ej. "stock_insuficiente". */
    readonly codigo: string,
    /** Mensaje legible por personas. */
    readonly detalle: string,
    /** Código HTTP; 0 si la petición ni siquiera llegó al servidor. */
    readonly estadoHttp: number,
  ) {
    super(detalle);
    this.name = "ErrorApi";
  }
}

function construirUrl(ruta: string): string {
  if (!URL_BASE) {
    throw new ErrorApi(
      "configuracion_invalida",
      "Falta la variable de entorno NEXT_PUBLIC_API_URL.",
      0,
    );
  }
  return `${URL_BASE.replace(/\/+$/, "")}/${ruta.replace(/^\/+/, "")}`;
}

function esRespuestaError(cuerpo: unknown): cuerpo is RespuestaError {
  return (
    typeof cuerpo === "object" &&
    cuerpo !== null &&
    typeof (cuerpo as RespuestaError).error === "string" &&
    typeof (cuerpo as RespuestaError).detalle === "string"
  );
}

async function leerJson(respuesta: Response): Promise<unknown> {
  const texto = await respuesta.text();
  if (!texto) return undefined;
  try {
    return JSON.parse(texto);
  } catch {
    return undefined;
  }
}

/**
 * Hace una petición a la API y devuelve el cuerpo JSON tipado.
 * Lanza `ErrorApi` si la red falla o el servidor responde con un código no 2xx.
 */
export async function solicitar<T>(ruta: string, opciones: RequestInit = {}): Promise<T> {
  const cabeceras = new Headers(opciones.headers);
  if (!cabeceras.has("Accept")) cabeceras.set("Accept", "application/json");
  if (opciones.body !== undefined && !cabeceras.has("Content-Type")) {
    cabeceras.set("Content-Type", "application/json");
  }

  let respuesta: Response;
  try {
    respuesta = await fetch(construirUrl(ruta), { ...opciones, headers: cabeceras });
  } catch (error) {
    // Errores propios (configuración) y cancelaciones se propagan tal cual.
    if (error instanceof ErrorApi) throw error;
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ErrorApi("sin_conexion", "No se pudo contactar con el servidor.", 0);
  }

  const cuerpo = await leerJson(respuesta);

  if (!respuesta.ok) {
    if (esRespuestaError(cuerpo)) {
      throw new ErrorApi(cuerpo.error, cuerpo.detalle, respuesta.status);
    }
    throw new ErrorApi(
      "error_http",
      `El servidor respondió con el código ${respuesta.status}.`,
      respuesta.status,
    );
  }

  return cuerpo as T;
}

type OpcionesSinCuerpo = Omit<RequestInit, "method" | "body">;

export const api = {
  get: <T>(ruta: string, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "GET" }),
  post: <T>(ruta: string, datos?: unknown, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "POST", body: JSON.stringify(datos ?? {}) }),
  put: <T>(ruta: string, datos?: unknown, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "PUT", body: JSON.stringify(datos ?? {}) }),
  patch: <T>(ruta: string, datos?: unknown, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "PATCH", body: JSON.stringify(datos ?? {}) }),
  delete: <T>(ruta: string, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "DELETE" }),
};
