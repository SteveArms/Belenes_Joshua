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

const fechaHora = new Intl.DateTimeFormat("es-PE", {
  timeZone: "America/Lima",
  weekday: "long",
  day: "numeric",
  month: "long",
  hour: "numeric",
  minute: "2-digit",
});

const fecha = new Intl.DateTimeFormat("es-PE", {
  timeZone: "America/Lima",
  day: "numeric",
  month: "short",
  year: "numeric",
});

/** Fecha y hora en hora de Lima: "jueves, 19 de noviembre, 11:05 p. m.". */
export function formatearFechaHora(iso: string) {
  return fechaHora.format(new Date(iso));
}

/** Fecha corta en hora de Lima: "19 nov 2026". */
export function formatearFecha(iso: string) {
  return fecha.format(new Date(iso));
}
