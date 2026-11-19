import type { ConfiguracionTienda } from "@/types/facturacion";

import { leerPublico } from "./publico";

const REVALIDACION = 300;

/** Datos públicos del local y del envío. Solo en Server Components. */
export function obtenerConfiguracionTienda() {
  return leerPublico<ConfiguracionTienda>("facturacion/configuracion/", REVALIDACION);
}
