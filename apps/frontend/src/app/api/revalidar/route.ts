import { timingSafeEqual } from "node:crypto";

import { revalidateTag } from "next/cache";

import { ETIQUETAS_REVALIDABLES } from "@/lib/api/etiquetas";

function error(codigo: string, detalle: string, estado: number) {
  return Response.json({ error: codigo, detalle }, { status: estado });
}

function secretoValido(cabecera: string | null): boolean {
  const secreto = process.env.REVALIDACION_SECRETO;
  if (!secreto || !cabecera?.startsWith("Bearer ")) return false;
  const recibido = Buffer.from(cabecera.slice("Bearer ".length));
  const esperado = Buffer.from(secreto);
  return recibido.length === esperado.length && timingSafeEqual(recibido, esperado);
}

function leerEtiquetas(cuerpo: unknown): string[] | null {
  const tags = (cuerpo as { tags?: unknown } | null)?.tags;
  if (!Array.isArray(tags) || tags.length === 0) return null;
  if (!tags.every((tag) => typeof tag === "string" && ETIQUETAS_REVALIDABLES.includes(tag))) {
    return null;
  }
  return [...new Set(tags as string[])];
}

/** El backend la llama tras cada cambio en el catálogo para que la tienda muestre los datos nuevos. */
export async function POST(request: Request) {
  if (!secretoValido(request.headers.get("authorization"))) {
    return error("no_autorizado", "Falta el secreto de revalidación o no es válido.", 401);
  }
  const etiquetas = leerEtiquetas(await request.json().catch(() => null));
  if (!etiquetas) {
    return error(
      "datos_invalidos",
      `Envía {"tags": [...]} con alguna de estas etiquetas: ${ETIQUETAS_REVALIDABLES.join(", ")}.`,
      400,
    );
  }
  // expire: 0 para que la siguiente visita ya vea el cambio, sin servir datos viejos.
  for (const etiqueta of etiquetas) revalidateTag(etiqueta, { expire: 0 });
  return Response.json({ revalidadas: etiquetas });
}
