import type { Variante } from "@/types/catalogo";
import type { DisponibilidadVariante } from "@/types/inventario";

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
