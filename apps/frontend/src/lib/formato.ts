const soles = new Intl.NumberFormat("es-PE", { style: "currency", currency: "PEN" });

/**
 * Formatea un precio en soles: "1234.5" → "S/ 1,234.50".
 * Acepta el decimal en texto tal como llega de la API, sin convertirlo a number.
 */
export function formatearPrecio(valor: string | number) {
  return soles.format(valor as Intl.StringNumericLiteral);
}

const medida = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 1 });

/** Formatea una medida en cm tal como llega de la API: "14.0" → "14", "12.5" → "12.5". */
export function formatearMedida(valor: string) {
  return medida.format(valor as Intl.StringNumericLiteral);
}
