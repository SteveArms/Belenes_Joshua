import type { RespuestaError } from "@/types/api";

/**
 * Cliente HTTP centralizado para la API de Django.
 * Todos los accesos al backend deben pasar por aquí, nunca con `fetch` suelto en componentes.
 *
 * La sesión vive en cookies httpOnly que pone el backend: este archivo nunca ve ni guarda tokens.
 */

// Next.js sustituye esta referencia en tiempo de build; debe leerse de forma literal.
const URL_BASE = process.env.NEXT_PUBLIC_API_URL;

const RUTA_REFRESH = "usuarios/token/refresh/";
const METODOS_SEGUROS = new Set(["GET", "HEAD", "OPTIONS"]);

/** Error lanzado por el cliente con el formato { error, detalle } de la API. */
export class ErrorApi extends Error {
  constructor(
    /** Código legible por máquina, p. ej. "stock_insuficiente". */
    readonly codigo: string,
    /** Mensaje legible por personas. */
    readonly detalle: string,
    /** Código HTTP; 0 si la petición ni siquiera llegó al servidor. */
    readonly estadoHttp: number,
    /** Mensajes por campo en los errores de validación. */
    readonly campos: Record<string, string[]> = {},
    /** Lo máximo que admite el backend, en los errores de cantidad del carrito. */
    readonly cantidadMaxima: number | null = null,
  ) {
    super(detalle);
    this.name = "ErrorApi";
  }
}

export interface OpcionesSolicitud extends RequestInit {
  /** Ante un 401, renueva la sesión una vez y repite la petición. Por defecto, sí. */
  renovarSesion?: boolean;
  /** Si la sesión no se puede renovar, manda a /login. Por defecto, sí. */
  redirigirAlLogin?: boolean;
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


// Respaldo por si el frontend vive en otro dominio y no puede leer la cookie csrftoken.
// No es un token de sesión: sin las cookies httpOnly no sirve para nada.
let csrfRecibido: string | null = null;

export function recordarTokenCsrf(token: string) {
  csrfRecibido = token;
}

function leerCookie(nombre: string): string | null {
  if (typeof document === "undefined") return null;
  const par = document.cookie.split("; ").find((cookie) => cookie.startsWith(`${nombre}=`));
  return par ? decodeURIComponent(par.slice(nombre.length + 1)) : null;
}

function tokenCsrf(): string | null {
  return leerCookie("csrftoken") ?? csrfRecibido;
}


async function enviar(ruta: string, opciones: RequestInit): Promise<Response> {
  const metodo = (opciones.method ?? "GET").toUpperCase();
  const cabeceras = new Headers(opciones.headers);
  if (!cabeceras.has("Accept")) cabeceras.set("Accept", "application/json");
  // Con FormData el navegador pone el Content-Type con su boundary.
  const esFormulario = opciones.body instanceof FormData;
  if (opciones.body !== undefined && !esFormulario && !cabeceras.has("Content-Type")) {
    cabeceras.set("Content-Type", "application/json");
  }
  if (!METODOS_SEGUROS.has(metodo)) {
    const csrf = tokenCsrf();
    if (csrf) cabeceras.set("X-CSRFToken", csrf);
  }

  try {
    return await fetch(construirUrl(ruta), {
      ...opciones,
      method: metodo,
      headers: cabeceras,
      credentials: "include",
    });
  } catch (error) {
    // Errores propios (configuración) y cancelaciones se propagan tal cual.
    if (error instanceof ErrorApi) throw error;
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ErrorApi("sin_conexion", "No se pudo contactar con el servidor.", 0);
  }
}

// Varias peticiones pueden recibir 401 a la vez: todas esperan la misma renovación,
// porque el backend invalida el refresh en cuanto se usa una vez.
let renovacionEnCurso: Promise<boolean> | null = null;

function renovarSesion(): Promise<boolean> {
  renovacionEnCurso ??= enviar(RUTA_REFRESH, { method: "POST" })
    .then((respuesta) => respuesta.ok)
    .catch(() => false)
    .finally(() => {
      renovacionEnCurso = null;
    });
  return renovacionEnCurso;
}

type ManejadorSesionExpirada = (rutaLogin: string) => void;

// Lo registra AuthProvider para limpiar el usuario y navegar con el router de Next.js.
let manejadorSesionExpirada: ManejadorSesionExpirada | null = null;

export function alExpirarSesion(manejador: ManejadorSesionExpirada | null) {
  manejadorSesionExpirada = manejador;
}

function irAlLogin() {
  if (typeof window === "undefined") return;
  const { pathname, search } = window.location;
  if (pathname === "/login") return;
  const rutaLogin = `/login?siguiente=${encodeURIComponent(`${pathname}${search}`)}`;
  if (manejadorSesionExpirada) {
    manejadorSesionExpirada(rutaLogin);
  } else {
    // Fuera de AuthProvider no hay router: se recarga la página.
    // eslint-disable-next-line @next/next/no-location-assign-relative-destination
    window.location.href = rutaLogin;
  }
}

/**
 * Hace una petición a la API y devuelve el cuerpo JSON tipado.
 * Lanza `ErrorApi` si la red falla o el servidor responde con un código no 2xx.
 */
export async function solicitar<T>(ruta: string, opciones: OpcionesSolicitud = {}): Promise<T> {
  const { renovarSesion: debeRenovar = true, redirigirAlLogin = true, ...init } = opciones;

  let respuesta = await enviar(ruta, init);

  if (respuesta.status === 401 && debeRenovar) {
    if (await renovarSesion()) {
      respuesta = await enviar(ruta, init);
    } else if (redirigirAlLogin) {
      irAlLogin();
    }
  }

  const cuerpo = await leerJson(respuesta);

  if (!respuesta.ok) {
    if (esRespuestaError(cuerpo)) {
      throw new ErrorApi(
        cuerpo.error,
        cuerpo.detalle,
        respuesta.status,
        cuerpo.campos,
        cuerpo.cantidad_maxima ?? null,
      );
    }
    throw new ErrorApi(
      "error_http",
      `El servidor respondió con el código ${respuesta.status}.`,
      respuesta.status,
    );
  }

  return cuerpo as T;
}

type OpcionesSinCuerpo = Omit<OpcionesSolicitud, "method" | "body">;

function enviarConProgreso(
  ruta: string,
  datos: FormData,
  alProgreso: (fraccion: number) => void,
): Promise<{ estado: number; cuerpo: unknown }> {
  return new Promise((resolver, rechazar) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", construirUrl(ruta));
    xhr.withCredentials = true;
    xhr.setRequestHeader("Accept", "application/json");
    const csrf = tokenCsrf();
    if (csrf) xhr.setRequestHeader("X-CSRFToken", csrf);
    xhr.upload.onprogress = (evento) => {
      if (evento.lengthComputable) alProgreso(evento.loaded / evento.total);
    };
    xhr.onload = () => {
      let cuerpo: unknown;
      try {
        cuerpo = xhr.responseText ? JSON.parse(xhr.responseText) : undefined;
      } catch {
        cuerpo = undefined;
      }
      resolver({ estado: xhr.status, cuerpo });
    };
    xhr.onerror = () => rechazar(new ErrorApi("sin_conexion", "No se pudo contactar con el servidor.", 0));
    xhr.send(datos);
  });
}

/**
 * POST multipart que informa el progreso de la subida (fetch no lo permite).
 * Ante un 401 renueva la sesión una vez y repite.
 */
export async function subirConProgreso<T>(
  ruta: string,
  datos: FormData,
  alProgreso: (fraccion: number) => void,
): Promise<T> {
  let respuesta = await enviarConProgreso(ruta, datos, alProgreso);
  if (respuesta.estado === 401 && (await renovarSesion())) {
    respuesta = await enviarConProgreso(ruta, datos, alProgreso);
  }
  if (respuesta.estado < 200 || respuesta.estado >= 300) {
    const { cuerpo } = respuesta;
    if (esRespuestaError(cuerpo)) {
      throw new ErrorApi(cuerpo.error, cuerpo.detalle, respuesta.estado, cuerpo.campos);
    }
    throw new ErrorApi("error_http", `El servidor respondió con el código ${respuesta.estado}.`, respuesta.estado);
  }
  return respuesta.cuerpo as T;
}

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
  /** POST multipart, por ejemplo para subir imágenes. */
  postFormulario: <T>(ruta: string, datos: FormData, opciones?: OpcionesSinCuerpo) =>
    solicitar<T>(ruta, { ...opciones, method: "POST", body: datos }),
};
