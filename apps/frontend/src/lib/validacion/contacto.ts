import { z } from "zod";

import type { AsuntoContacto } from "@/types/contacto";

import { esCelular, MENSAJE_CELULAR, normalizarCelular } from "./usuarios";

export const MAX_MENSAJE = 2000;

export const ASUNTOS: { valor: AsuntoContacto; etiqueta: string }[] = [
  { valor: "consulta_producto", etiqueta: "Consulta sobre un producto" },
  { valor: "pedido", etiqueta: "Sobre un pedido" },
  { valor: "envios", etiqueta: "Envíos y entregas" },
  { valor: "otro", etiqueta: "Otro" },
];

const VALORES_ASUNTO = ASUNTOS.map((asunto) => asunto.valor) as [AsuntoContacto, ...AsuntoContacto[]];

export const esquemaContacto = z.object({
  nombre: z.string().trim().min(1, "Escribe tu nombre.").max(120, "Usa como máximo 120 caracteres."),
  email: z
    .string()
    .trim()
    .min(1, "Escribe tu correo electrónico.")
    .pipe(z.email("Escribe un correo válido, como nombre@ejemplo.com.")),
  telefono: z
    .string()
    .transform(normalizarCelular)
    .refine((valor) => valor === "" || esCelular(valor), MENSAJE_CELULAR),
  // Empieza vacío en el selector.
  asunto: z.string().pipe(z.enum(VALORES_ASUNTO, { error: "Elige el motivo de tu consulta." })),
  mensaje: z
    .string()
    .trim()
    .min(1, "Escribe tu mensaje.")
    .max(MAX_MENSAJE, `Usa como máximo ${MAX_MENSAJE} caracteres.`),
  sitio_web: z.string(),
});

export type EntradaFormularioContacto = z.input<typeof esquemaContacto>;
export type DatosFormularioContacto = z.output<typeof esquemaContacto>;
