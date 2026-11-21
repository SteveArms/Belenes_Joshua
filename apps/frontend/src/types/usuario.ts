import type { AccesoPanel } from "./panel/acceso";

/** Datos de la cuenta (perfil/). Nunca incluye tokens. */
export interface DatosCuenta {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  telefono: string;
  /** Fecha ISO 8601. */
  fecha_creacion: string;
}

/** Usuario de la sesión (login/, registro/ y yo/): la cuenta más su acceso al panel. */
export type Usuario = DatosCuenta & AccesoPanel;

export interface DatosLogin {
  email: string;
  password: string;
}

export interface DatosRegistro {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  /** Celular opcional; el backend lo guarda con 9 dígitos. */
  telefono?: string;
}

/** PATCH /usuarios/perfil/: el email no se edita. */
export type DatosPerfil = Partial<Pick<DatosCuenta, "first_name" | "last_name" | "telefono">>;

export interface DatosCambioPassword {
  password_actual: string;
  password_nueva: string;
}

export interface Direccion {
  id: number;
  nombre_destinatario: string;
  direccion: string;
  ciudad: string;
  departamento: string;
  referencia: string;
  telefono: string;
  es_principal: boolean;
}

export type DatosDireccion = Omit<Direccion, "id" | "referencia" | "es_principal"> & {
  referencia?: string;
  es_principal?: boolean;
};

/** GET /usuarios/csrf/ */
export interface RespuestaCsrf {
  csrftoken: string;
}
