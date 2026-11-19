import { z } from "zod";

// Solo mejora la experiencia: la validación real (validadores de contraseña de Django,
// email único) la hace el backend.

const email = z
  .string()
  .trim()
  .min(1, "Escribe tu correo electrónico.")
  .pipe(z.email("Escribe un correo válido, como nombre@ejemplo.com."));

export const esquemaLogin = z.object({
  email,
  password: z.string().min(1, "Escribe tu contraseña."),
});

export const MENSAJE_CELULAR = "Escribe un celular de 9 dígitos que empiece con 9, como 987654321.";

export function normalizarCelular(valor: string) {
  const digitos = valor.replace(/\D/g, "");
  return digitos.length === 11 && digitos.startsWith("51") ? digitos.slice(2) : digitos;
}

export function esCelular(valor: string) {
  return /^9\d{8}$/.test(valor);
}

export const AYUDA_PASSWORD = "Usa al menos 8 caracteres, sin que sean solo números.";

export const esquemaRegistro = z
  .object({
    first_name: z.string().trim().min(1, "Escribe tu nombre.").max(150, "Usa como máximo 150 caracteres."),
    last_name: z
      .string()
      .trim()
      .min(1, "Escribe tu apellido.")
      .max(150, "Usa como máximo 150 caracteres."),
    email,
    telefono: z
      .string()
      .default("")
      .transform(normalizarCelular)
      .refine((valor) => valor === "" || esCelular(valor), MENSAJE_CELULAR),
    password: z
      .string()
      .min(8, "Usa al menos 8 caracteres.")
      .refine((valor) => !/^\d+$/.test(valor), "Añade letras o símbolos: no puede ser solo números."),
    confirmacion: z.string().min(1, "Repite la contraseña."),
  })
  .refine((datos) => datos.password === datos.confirmacion, {
    path: ["confirmacion"],
    message: "Las contraseñas no coinciden. Escríbela otra vez.",
  });

export type DatosFormularioLogin = z.infer<typeof esquemaLogin>;
export type DatosFormularioRegistro = z.infer<typeof esquemaRegistro>;
export type EntradaFormularioRegistro = z.input<typeof esquemaRegistro>;

const MENSAJE_TELEFONO = "Escribe solo números, espacios y guiones, con un + inicial si hace falta.";
const PATRON_TELEFONO = /^\+?[0-9][0-9 -]{5,18}$/;

const textoObligatorio = (mensaje: string, maximo = 150) =>
  z.string().trim().min(1, mensaje).max(maximo, `Usa como máximo ${maximo} caracteres.`);

export const esquemaPerfil = z.object({
  first_name: textoObligatorio("Escribe tu nombre."),
  last_name: textoObligatorio("Escribe tu apellido."),
  telefono: z
    .string()
    .trim()
    .refine((valor) => valor === "" || PATRON_TELEFONO.test(valor), MENSAJE_TELEFONO),
});

export const esquemaDireccion = z.object({
  nombre_destinatario: textoObligatorio("Escribe quién recibe el pedido."),
  direccion: textoObligatorio("Escribe la dirección.", 255),
  ciudad: textoObligatorio("Escribe la ciudad.", 100),
  departamento: textoObligatorio("Escribe el departamento.", 100),
  referencia: z.string().trim().max(255, "Usa como máximo 255 caracteres."),
  telefono: z.string().trim().regex(PATRON_TELEFONO, MENSAJE_TELEFONO),
  es_principal: z.boolean(),
});

export const esquemaCambioPassword = z
  .object({
    password_actual: z.string().min(1, "Escribe tu contraseña actual."),
    password_nueva: z
      .string()
      .min(8, "Usa al menos 8 caracteres.")
      .refine((valor) => !/^\d+$/.test(valor), "Añade letras o símbolos: no puede ser solo números."),
    confirmacion: z.string().min(1, "Repite la contraseña nueva."),
  })
  .refine((datos) => datos.password_nueva === datos.confirmacion, {
    path: ["confirmacion"],
    message: "Las contraseñas no coinciden. Escríbela otra vez.",
  });

export type DatosFormularioPerfil = z.infer<typeof esquemaPerfil>;
export type DatosFormularioDireccion = z.infer<typeof esquemaDireccion>;
export type DatosFormularioCambioPassword = z.infer<typeof esquemaCambioPassword>;
