/** Etiquetas de caché que el backend puede revalidar con POST /api/revalidar. */
export const ETIQUETA_CATALOGO = "catalogo";
export const ETIQUETA_CONFIGURACION = "configuracion";
export const ETIQUETA_NOSOTROS = "nosotros";

export const ETIQUETAS_REVALIDABLES: readonly string[] = [
  ETIQUETA_CATALOGO,
  ETIQUETA_CONFIGURACION,
  ETIQUETA_NOSOTROS,
];
