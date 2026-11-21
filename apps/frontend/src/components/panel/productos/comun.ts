import type { CategoriaPanel } from "@/types/panel";

export interface OpcionCategoria {
  id: number;
  etiqueta: string;
  activa: boolean;
}

/** Categorías en orden de árbol: "Complementos", "Complementos › Árboles"… */
export function aplanarCategorias(categorias: CategoriaPanel[]): OpcionCategoria[] {
  return categorias.flatMap((principal) => [
    { id: principal.id, etiqueta: principal.nombre, activa: principal.activa },
    ...principal.subcategorias.map((sub) => ({
      id: sub.id,
      etiqueta: `${principal.nombre} › ${sub.nombre}`,
      activa: sub.activa && principal.activa,
    })),
  ]);
}
