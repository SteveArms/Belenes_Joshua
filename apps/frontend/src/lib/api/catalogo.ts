import { cacheLife } from "next/cache";

import type { ResultadoApi } from "@/types/api";
import type {
  Categoria,
  CategoriaArbol,
  FiltrosProductos,
  ProductoDetalle,
  ProductoResumen,
  RespuestaPaginada,
  Tamano,
} from "@/types/catalogo";

import { construirConsultaProductos } from "@/lib/catalogo/filtros";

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

export function obtenerCategoriasDestacadas() {
  return leerPublico<Categoria[]>("catalogo/categorias/?destacadas=true");
}

export function obtenerArbolCategorias() {
  return leerPublico<CategoriaArbol[]>("catalogo/categorias/");
}

export function obtenerTamanos() {
  return leerPublico<Tamano[]>("catalogo/tamanos/");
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
