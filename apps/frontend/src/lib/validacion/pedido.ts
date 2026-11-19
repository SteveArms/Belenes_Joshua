import { z } from "zod";

import type { DatosPedido } from "@/types/facturacion";

// Solo mejora la experiencia: el backend vuelve a validar todo.

export const MENSAJE_TELEFONO = "Escribe un celular de 9 dígitos que empiece con 9, como 987654321.";

const PATRON_CELULAR = /^9\d{8}$/;

export function normalizarCelular(valor: string) {
  const digitos = valor.replace(/\D/g, "");
  return digitos.length === 11 && digitos.startsWith("51") ? digitos.slice(2) : digitos;
}

const maximo = (limite: number) => `Usa como máximo ${limite} caracteres.`;

export const esquemaPedido = z
  .object({
    nombre_completo: z.string().trim().min(1, "Escribe tu nombre completo.").max(150, maximo(150)),
    telefono: z
      .string()
      .transform(normalizarCelular)
      .refine((valor) => PATRON_CELULAR.test(valor), MENSAJE_TELEFONO),
    email: z
      .string()
      .trim()
      .refine(
        (valor) => valor === "" || z.email().safeParse(valor).success,
        "Escribe un correo válido, como nombre@ejemplo.com.",
      ),
    notas: z.string().trim().max(500, maximo(500)),
    metodo_entrega: z.enum(["recojo_local", "envio_domicilio"]),
    direccion: z.string().trim().max(255, maximo(255)),
    distrito: z.string().trim().max(100, maximo(100)),
    referencia: z.string().trim().max(255, maximo(255)),
  })
  .superRefine((datos, contexto) => {
    if (datos.metodo_entrega !== "envio_domicilio") return;
    const obligatorios = {
      direccion: "Escribe la dirección de entrega.",
      distrito: "Escribe el distrito.",
      referencia: "Escribe una referencia para encontrar tu casa.",
    } as const;
    for (const [campo, mensaje] of Object.entries(obligatorios)) {
      if (!datos[campo as keyof typeof obligatorios]) {
        contexto.addIssue({ code: "custom", path: [campo], message: mensaje });
      }
    }
  });

export type DatosFormularioPedido = z.input<typeof esquemaPedido>;

export const CAMPOS_PEDIDO = [
  "nombre_completo",
  "telefono",
  "email",
  "notas",
  "metodo_entrega",
  "direccion",
  "distrito",
  "referencia",
] as const satisfies readonly (keyof DatosPedido)[];
