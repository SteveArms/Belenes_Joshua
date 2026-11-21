const hora = new Intl.DateTimeFormat("es-PE", {
  timeZone: "America/Lima",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});

/** Hora de Lima en 24 h: "14:30". */
export function formatearHora(fecha: Date) {
  return hora.format(fecha);
}

const diaCorto = new Intl.DateTimeFormat("es-PE", {
  timeZone: "UTC",
  day: "numeric",
  month: "short",
});

/** Fecha "YYYY-MM-DD" de la API (ya en hora de Lima) como "14 nov". */
export function formatearDia(fechaIso: string) {
  return diaCorto.format(new Date(`${fechaIso}T00:00:00Z`));
}

/** Celular peruano en grupos de tres: "958412309" → "958 412 309". */
export function formatearTelefono(telefono: string) {
  return /^\d{9}$/.test(telefono) ? telefono.replace(/(\d{3})(\d{3})(\d{3})/, "$1 $2 $3") : telefono;
}

const solesEnteros = new Intl.NumberFormat("es-PE", {
  style: "currency",
  currency: "PEN",
  maximumFractionDigits: 0,
});

/** Monto redondeado para tarjetas de resumen: "8420.50" → "S/ 8,421". */
export function formatearSolesEnteros(valor: string) {
  return solesEnteros.format(valor as Intl.StringNumericLiteral);
}

const entero = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 1 });

/** Eje del gráfico: 2000 → "S/ 2k", 500 → "S/ 500". */
export function formatearSolesCorto(valor: number) {
  return valor >= 1000 ? `S/ ${entero.format(valor / 1000)}k` : `S/ ${entero.format(valor)}`;
}

/** Variación con signo: 14 → "+14 %", -3.5 → "−3.5 %". */
export function formatearVariacion(valor: number) {
  const signo = valor > 0 ? "+" : valor < 0 ? "−" : "";
  return `${signo}${entero.format(Math.abs(valor))} %`;
}

/** Mensaje para la persona a partir de un error de la API. */
export function mensajeDeError(error: unknown, porDefecto = "No se pudieron cargar los datos.") {
  if (error && typeof error === "object" && "detalle" in error && typeof error.detalle === "string") {
    return (error as { codigo?: string }).codigo === "sin_conexion"
      ? "No hay conexión con el servidor. Revisa tu conexión e inténtalo de nuevo."
      : error.detalle;
  }
  return porDefecto;
}
