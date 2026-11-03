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
