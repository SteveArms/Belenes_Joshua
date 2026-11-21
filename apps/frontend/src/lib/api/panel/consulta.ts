type ValorFiltro = string | number | boolean | null | undefined;

/** "?a=1&b=x" con los filtros que tienen valor; "" si no hay ninguno. */
export function construirConsulta(filtros: object = {}): string {
  const parametros = new URLSearchParams();
  for (const [clave, valor] of Object.entries(filtros) as [string, ValorFiltro][]) {
    if (valor === undefined || valor === null || valor === "") continue;
    parametros.set(clave, String(valor));
  }
  const texto = parametros.toString();
  return texto ? `?${texto}` : "";
}
