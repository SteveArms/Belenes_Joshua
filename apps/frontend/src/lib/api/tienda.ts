import type { ConfiguracionTienda } from "@/types/facturacion";

import { ETIQUETA_CONFIGURACION } from "./etiquetas";
import { leerPublico } from "./publico";

const REVALIDACION = 300;

/** Datos públicos del local, del envío y de contacto. Solo en Server Components. */
export function obtenerConfiguracionTienda() {
  return leerPublico<ConfiguracionTienda>("facturacion/configuracion/", REVALIDACION, [
    ETIQUETA_CONFIGURACION,
  ]);
}
