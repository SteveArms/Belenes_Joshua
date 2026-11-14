import { cacheLife } from "next/cache";

import type { ResultadoApi } from "@/types/api";
import type {
  Categoria,
  FiltrosProductos,
  ProductoDetalle,
  ProductoResumen,
  RespuestaPaginada,
} from "@/types/catalogo";

import { api, ErrorApi } from "./cliente";

const REVALIDACION = 300;
const REINTENTO_TRAS_FALLO = 30;

const PUBLICO = {
  renovarSesion: false,
  redirigirAlLogin: false,
  next: { revalidate: REVALIDACION },
} as const;

async function leerPublico<T>(ruta: string): Promise<ResultadoApi<T>> {
  "use cache";
  try {
    const datos = await api.get<T>(ruta, PUBLICO);
    cacheLife({ revalidate: REVALIDACION });
    return { ok: true, datos };
  } catch (error) {
    cacheLife({ revalidate: REINTENTO_TRAS_FALLO });
    if (error instanceof ErrorApi) {
      return { ok: false, error: error.codigo, estadoHttp: error.estadoHttp };
    }
    return { ok: false, error: "error_desconocido", estadoHttp: 0 };
  }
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

export function obtenerCategorias({ soloDestacadas = false } = {}) {
  return leerPublico<Categoria[]>(
    `catalogo/categorias/${soloDestacadas ? "?destacadas=true" : ""}`,
  );
}

export function obtenerProductosDestacados() {
  return leerPublico<ProductoResumen[]>("catalogo/productos/destacados/");
}

export function listarProductos(filtros: FiltrosProductos = {}) {
  return leerPublico<RespuestaPaginada<ProductoResumen>>(
    `catalogo/productos/${construirConsultaProductos(filtros)}`,
  );
}

export function obtenerProducto(slug: string) {
  return leerPublico<ProductoDetalle>(`catalogo/productos/${encodeURIComponent(slug)}/`);
}

export function obtenerRelacionados(slug: string) {
  return leerPublico<ProductoResumen[]>(
    `catalogo/productos/${encodeURIComponent(slug)}/relacionados/`,
  );
}
