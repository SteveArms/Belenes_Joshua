import type { Variante } from "@/types/catalogo";
import type { DisponibilidadVariante } from "@/types/inventario";

const SLUG_UNICO = "unico";

/** Con una sola variante "Único" no hay tamaños que elegir. */
export function tieneTamanos(variantes: Variante[]) {
  return variantes.length > 1 || variantes[0]?.slug !== SLUG_UNICO;
}

export type MapaDisponibilidad = Record<number, DisponibilidadVariante> | null;

export function estaAgotada(variante: Variante, disponibilidad: MapaDisponibilidad) {
  return disponibilidad?.[variante.id]?.estado === "agotado";
}

/** La del ?tamano= de la URL; si no hay, la primera con stock; si ninguna tiene, la primera. */
export function elegirVariante(
  variantes: Variante[],
  pedido: string | null,
  disponibilidad: MapaDisponibilidad,
) {
  return (
    variantes.find((variante) => variante.slug === pedido) ??
    variantes.find((variante) => !estaAgotada(variante, disponibilidad)) ??
    variantes[0]
  );
}
