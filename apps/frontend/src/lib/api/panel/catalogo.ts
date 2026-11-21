import type {
  CategoriaPanel,
  DatosCategoria,
  DatosImagen,
  DatosNuevoProducto,
  DatosProducto,
  DatosVariante,
  FiltrosProductos,
  PaginaPanel,
  ProductoEnLista,
  ProductoPanel,
  ResumenCatalogo,
} from "@/types/panel";

import { api, subirConProgreso } from "../cliente";
import { construirConsulta } from "./consulta";

const BASE = "panel/catalogo";
const producto = (id: number) => `${BASE}/productos/${id}/`;

// Categorías

export function listarCategorias(opciones?: { signal?: AbortSignal }) {
  return api.get<CategoriaPanel[]>(`${BASE}/categorias/`, opciones);
}

export function crearCategoria(datos: DatosCategoria) {
  return api.post<CategoriaPanel>(`${BASE}/categorias/`, datos);
}

/** También activa o desactiva con { activa }. */
export function editarCategoria(id: number, datos: Partial<DatosCategoria>) {
  return api.patch<CategoriaPanel>(`${BASE}/categorias/${id}/`, datos);
}

// Productos

export function listarProductos(filtros: FiltrosProductos = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<PaginaPanel<ProductoEnLista>>(
    `${BASE}/productos/${construirConsulta(filtros)}`,
    opciones,
  );
}

export function obtenerResumenCatalogo(opciones?: { signal?: AbortSignal }) {
  return api.get<ResumenCatalogo>(`${BASE}/productos/resumen/`, opciones);
}

export function obtenerProducto(id: number, opciones?: { signal?: AbortSignal }) {
  return api.get<ProductoPanel>(producto(id), opciones);
}

export function crearProducto(datos: DatosNuevoProducto) {
  return api.post<ProductoPanel>(`${BASE}/productos/`, datos);
}

/** También activa, desactiva y destaca con { activo } y { es_destacado }. */
export function editarProducto(id: number, datos: Partial<DatosProducto>) {
  return api.patch<ProductoPanel>(producto(id), datos);
}

// Variantes

export function crearVariante(productoId: number, datos: DatosVariante) {
  return api.post<ProductoPanel>(`${producto(productoId)}variantes/`, datos);
}

export function editarVariante(productoId: number, varianteId: number, datos: Partial<DatosVariante>) {
  return api.patch<ProductoPanel>(`${producto(productoId)}variantes/${varianteId}/`, datos);
}

/** `ids` debe incluir todas las variantes del producto, en el orden nuevo. */
export function reordenarVariantes(productoId: number, ids: number[]) {
  return api.post<ProductoPanel>(`${producto(productoId)}variantes/orden/`, { ids });
}

// Imágenes

export function subirImagen(
  productoId: number,
  archivo: File,
  textoAlternativo: string,
  { esPrincipal = false, alProgreso }: { esPrincipal?: boolean; alProgreso?: (fraccion: number) => void } = {},
) {
  const datos = new FormData();
  datos.set("imagen", archivo);
  datos.set("texto_alternativo", textoAlternativo);
  datos.set("es_principal", String(esPrincipal));
  const ruta = `${producto(productoId)}imagenes/`;
  if (alProgreso) return subirConProgreso<ProductoPanel>(ruta, datos, alProgreso);
  return api.postFormulario<ProductoPanel>(ruta, datos);
}

export function editarImagen(productoId: number, imagenId: number, datos: DatosImagen) {
  return api.patch<ProductoPanel>(`${producto(productoId)}imagenes/${imagenId}/`, datos);
}

export function eliminarImagen(productoId: number, imagenId: number) {
  return api.delete<ProductoPanel>(`${producto(productoId)}imagenes/${imagenId}/`);
}

/** `ids` debe incluir todas las imágenes del producto, en el orden nuevo. */
export function reordenarImagenes(productoId: number, ids: number[]) {
  return api.post<ProductoPanel>(`${producto(productoId)}imagenes/orden/`, { ids });
}
