import type {
  DatosCambioPassword,
  DatosCuenta,
  DatosDireccion,
  DatosLogin,
  DatosPerfil,
  DatosRegistro,
  Direccion,
  RespuestaCsrf,
  Usuario,
} from "@/types/usuario";

import { api, recordarTokenCsrf } from "./cliente";

// En estas rutas un 401 no significa "sesión caducada", así que no se renueva ni se redirige.
const SIN_SESION = { renovarSesion: false, redirigirAlLogin: false } as const;

let csrfListo: Promise<void> | null = null;

/** Pide la cookie csrftoken. Hay que llamarla antes del primer POST. */
export function obtenerCsrf() {
  csrfListo = api
    .get<RespuestaCsrf>("usuarios/csrf/", SIN_SESION)
    .then(({ csrftoken }) => recordarTokenCsrf(csrftoken))
    .catch((error) => {
      csrfListo = null;
      throw error;
    });
  return csrfListo;
}

// Si se envía el formulario antes de que termine la carga inicial, espera al token.
export async function asegurarCsrf() {
  await (csrfListo ?? obtenerCsrf());
}

export async function login(datos: DatosLogin) {
  await asegurarCsrf();
  return api.post<Usuario>("usuarios/login/", datos, SIN_SESION);
}

export async function registro(datos: DatosRegistro) {
  await asegurarCsrf();
  return api.post<Usuario>("usuarios/registro/", datos, SIN_SESION);
}

export function logout() {
  return api.post<void>("usuarios/token/logout/", undefined, SIN_SESION);
}

/**
 * Devuelve el usuario de la sesión. Renueva la sesión si el access caducó, pero no
 * redirige: quien llama decide qué hacer con un visitante sin sesión.
 */
export function obtenerUsuarioActual(opciones?: { signal?: AbortSignal }) {
  return api.get<Usuario>("usuarios/yo/", { ...opciones, redirigirAlLogin: false });
}

export function obtenerPerfil() {
  return api.get<DatosCuenta>("usuarios/perfil/");
}

export function actualizarPerfil(datos: DatosPerfil) {
  return api.patch<DatosCuenta>("usuarios/perfil/", datos);
}

export function cambiarPassword(datos: DatosCambioPassword) {
  return api.post<void>("usuarios/cambiar-password/", datos);
}

export function listarDirecciones() {
  return api.get<Direccion[]>("usuarios/direcciones/");
}

export function obtenerDireccion(id: number) {
  return api.get<Direccion>(`usuarios/direcciones/${id}/`);
}

export function crearDireccion(datos: DatosDireccion) {
  return api.post<Direccion>("usuarios/direcciones/", datos);
}

export function actualizarDireccion(id: number, datos: Partial<DatosDireccion>) {
  return api.patch<Direccion>(`usuarios/direcciones/${id}/`, datos);
}

export function eliminarDireccion(id: number) {
  return api.delete<void>(`usuarios/direcciones/${id}/`);
}

/** Marca la dirección como principal; el backend desmarca la anterior. */
export function marcarDireccionPrincipal(id: number) {
  return actualizarDireccion(id, { es_principal: true });
}
