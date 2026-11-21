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

import { ETIQUETA_CATALOGO } from "./etiquetas";
import { leerPublico as leer } from "./publico";

const REVALIDACION = 300;

function leerPublico<T>(ruta: string) {
  return leer<T>(ruta, REVALIDACION, [ETIQUETA_CATALOGO]);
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
