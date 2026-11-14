import type { FiltrosProductos, OrdenProductos } from "@/types/catalogo";

export const ORDENES: { valor: OrdenProductos; etiqueta: string }[] = [
  { valor: "recientes", etiqueta: "Más recientes" },
  { valor: "precio_asc", etiqueta: "Precio: de menor a mayor" },
  { valor: "precio_desc", etiqueta: "Precio: de mayor a menor" },
  { valor: "nombre", etiqueta: "Nombre (A–Z)" },
];

type Parametros = URLSearchParams | Record<string, string | string[] | undefined>;

const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const PRECIO = /^\d{1,8}(?:\.\d{1,2})?$/;

export function esPrecioValido(valor: string) {
  return PRECIO.test(valor);
}

function leer(parametros: Parametros, clave: string) {
  const valor =
    parametros instanceof URLSearchParams ? parametros.get(clave) : parametros[clave];
  const texto = Array.isArray(valor) ? valor[0] : valor;
  return texto?.trim() || undefined;
}

export function leerFiltros(parametros: Parametros): FiltrosProductos {
  const categoria = leer(parametros, "categoria");
  const precioMin = leer(parametros, "precio_min");
  const precioMax = leer(parametros, "precio_max");
  const orden = leer(parametros, "orden");
  const pagina = Number(leer(parametros, "pagina"));
  return {
    categoria: categoria && SLUG.test(categoria) ? categoria : undefined,
    precioMin: precioMin && PRECIO.test(precioMin) ? precioMin : undefined,
    precioMax: precioMax && PRECIO.test(precioMax) ? precioMax : undefined,
    busqueda: leer(parametros, "q")?.slice(0, 100),
    conDescuento: leer(parametros, "con_descuento") === "true",
    orden: ORDENES.some((opcion) => opcion.valor === orden) ? (orden as OrdenProductos) : undefined,
    pagina: Number.isInteger(pagina) && pagina > 1 ? pagina : undefined,
  };
}

export function construirConsultaProductos(filtros: FiltrosProductos = {}) {
  const parametros = new URLSearchParams();
  if (filtros.categoria) parametros.set("categoria", filtros.categoria);
  if (filtros.precioMin) parametros.set("precio_min", filtros.precioMin);
  if (filtros.precioMax) parametros.set("precio_max", filtros.precioMax);
  if (filtros.busqueda?.trim()) parametros.set("q", filtros.busqueda.trim());
  if (filtros.conDescuento) parametros.set("con_descuento", "true");
  if (filtros.orden && filtros.orden !== "recientes") parametros.set("orden", filtros.orden);
  if (filtros.pagina && filtros.pagina > 1) parametros.set("pagina", String(filtros.pagina));
  const consulta = parametros.toString();
  return consulta ? `?${consulta}` : "";
}

export function urlCatalogo(filtros: FiltrosProductos = {}) {
  return `/catalogo${construirConsultaProductos(filtros)}`;
}

export function contarFiltrosActivos(filtros: FiltrosProductos) {
  return [
    filtros.categoria,
    filtros.precioMin || filtros.precioMax,
    filtros.conDescuento,
    filtros.busqueda,
  ].filter(Boolean).length;
}
