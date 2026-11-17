import type { ResultadoApi } from "@/types/api";
import type { DisponibilidadProducto, DisponibilidadVariante } from "@/types/inventario";

import { leerPublico } from "./publico";

// El stock cambia seguido: caché corta.
const REVALIDACION = 30;
const MAXIMO_IDS = 50;

function consultaIds(ids: number[]) {
  // Ordenados y sin repetir para que la misma página reutilice la caché.
  return [...new Set(ids)].sort((a, b) => a - b).slice(0, MAXIMO_IDS).join(",");
}

async function leerDisponibilidad<T>(ruta: string, ids: number[]): Promise<ResultadoApi<T[]>> {
  if (ids.length === 0) return { ok: true, datos: [] };
  return leerPublico<T[]>(`inventario/disponibilidad/${ruta}/?ids=${consultaIds(ids)}`, REVALIDACION);
}

export function obtenerDisponibilidadVariantes(ids: number[]) {
  return leerDisponibilidad<DisponibilidadVariante>("variantes", ids);
}

export function obtenerDisponibilidadProductos(ids: number[]) {
  return leerDisponibilidad<DisponibilidadProducto>("productos", ids);
}

/** Ids de los productos agotados; vacío si la API falla, así no se marca nada. */
export async function obtenerProductosAgotados(ids: number[]) {
  const resultado = await obtenerDisponibilidadProductos(ids);
  if (!resultado.ok) return new Set<number>();
  return new Set(resultado.datos.filter((d) => d.agotado).map((d) => d.producto_id));
}

/** Disponibilidad por id de variante, o null si la API falla. */
export async function obtenerMapaDisponibilidad(ids: number[]) {
  const resultado = await obtenerDisponibilidadVariantes(ids);
  if (!resultado.ok) return null;
  return Object.fromEntries(resultado.datos.map((d) => [d.variante_id, d])) as Record<
    number,
    DisponibilidadVariante
  >;
}
