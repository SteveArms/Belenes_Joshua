import { z } from "zod";

// Solo mejora la experiencia: el backend valida todo de nuevo (unicidad, reglas de negocio).

const DECIMAL = /^\d{1,8}(\.\d{1,2})?$/;
const MEDIDA = /^\d{1,5}(\.\d)?$/;
const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

/** "Portal Rústico Nro 1" → "portal-rustico-nro-1". */
export function generarSlug(texto: string) {
  return texto
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 160);
}

const opcional = (patron: RegExp, mensaje: string) =>
  z
    .string()
    .trim()
    .refine((valor) => valor === "" || patron.test(valor), mensaje);

export const esquemaVariante = z
  .object({
    /** null: tamaño nuevo, aún sin guardar. */
    id: z.number().nullable(),
    clave: z.string(),
    nombre: z.string().trim().min(1, 'Escribe el tamaño, como "Nro 1" o "Único".').max(50, "Usa como máximo 50 caracteres."),
    sku: z.string().trim().max(64, "Usa como máximo 64 caracteres."),
    precio: z
      .string()
      .trim()
      .min(1, "Escribe el precio.")
      .refine((valor) => DECIMAL.test(valor), "Escribe el precio con hasta dos decimales, como 145.00.")
      .refine((valor) => Number(valor) > 0, "El precio debe ser mayor que cero."),
    precio_anterior: opcional(DECIMAL, "Escribe el precio con hasta dos decimales, como 180.00."),
    alto_cm: opcional(MEDIDA, "Escribe la medida en cm, como 25 o 25.5."),
    ancho_cm: opcional(MEDIDA, "Escribe la medida en cm, como 18 o 18.5."),
    activa: z.boolean(),
  })
  .superRefine((variante, ctx) => {
    const anterior = variante.precio_anterior;
    if (anterior && DECIMAL.test(variante.precio) && Number(anterior) <= Number(variante.precio)) {
      ctx.addIssue({
        code: "custom",
        path: ["precio_anterior"],
        message: "Debe ser mayor que el precio actual, o déjalo vacío.",
      });
    }
  });

export const esquemaProducto = z
  .object({
    nombre: z.string().trim().min(1, "Escribe el nombre del producto.").max(150, "Usa como máximo 150 caracteres."),
    slug: opcional(SLUG, "Usa solo minúsculas, números y guiones, como portal-rustico.").pipe(
      z.string().max(170, "Usa como máximo 170 caracteres."),
    ),
    categoria_id: z.string().min(1, "Elige una categoría."),
    descripcion_corta: z.string().trim().max(200, "Usa como máximo 200 caracteres."),
    descripcion: z.string().trim().max(5000, "Usa como máximo 5000 caracteres."),
    disponible_desde: z.string(),
    disponible_hasta: z.string(),
    activo: z.boolean(),
    es_destacado: z.boolean(),
    variantes: z.array(esquemaVariante),
  })
  .superRefine((producto, ctx) => {
    if (producto.disponible_desde && producto.disponible_hasta && producto.disponible_desde > producto.disponible_hasta) {
      ctx.addIssue({
        code: "custom",
        path: ["disponible_hasta"],
        message: "La fecha de fin debe ser posterior a la de inicio.",
      });
    }
    if (producto.activo && !producto.variantes.some((variante) => variante.activa)) {
      ctx.addIssue({
        code: "custom",
        path: ["variantes"],
        message: 'Un producto activo necesita al menos un tamaño activo. Si no tiene tamaños, agrega uno "Único".',
      });
    }
    const vistos = new Set<string>();
    producto.variantes.forEach((variante, indice) => {
      const nombre = variante.nombre.trim().toLowerCase();
      if (nombre && vistos.has(nombre)) {
        ctx.addIssue({ code: "custom", path: ["variantes", indice, "nombre"], message: "Ya hay otro tamaño con este nombre." });
      }
      vistos.add(nombre);
    });
  });

export type DatosFormularioProducto = z.input<typeof esquemaProducto>;
export type DatosFormularioVariante = z.input<typeof esquemaVariante>;
