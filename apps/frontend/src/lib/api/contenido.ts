import type { ContenidoNosotros } from "@/types/contenido";

import { ETIQUETA_NOSOTROS } from "./etiquetas";
import { leerPublico } from "./publico";

const REVALIDACION = 300;

/** Contenido de la página Nosotros. Solo en Server Components. */
export function obtenerPaginaNosotros() {
  return leerPublico<ContenidoNosotros>("contenido/nosotros/", REVALIDACION, [ETIQUETA_NOSOTROS]);
}
