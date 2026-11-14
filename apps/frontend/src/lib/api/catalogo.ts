import { cacheLife } from "next/cache";

import type { Categoria, ProductoResumen } from "@/types/catalogo";

import { api } from "./cliente";

// Solo para Server Components. Con cacheComponents activado, fetch solo se cachea dentro de
// "use cache": next.revalidate por sí solo no tendría efecto.
const PUBLICO = {
  renovarSesion: false,
  redirigirAlLogin: false,
  next: { revalidate: 300 },
} as const;

export async function obtenerCategoriasDestacadas() {
  "use cache";
  cacheLife({ revalidate: 300 });
  return api.get<Categoria[]>("catalogo/categorias/?destacadas=true", PUBLICO);
}

export async function obtenerProductosDestacados() {
  "use cache";
  cacheLife({ revalidate: 300 });
  return api.get<ProductoResumen[]>("catalogo/productos/destacados/", PUBLICO);
}
