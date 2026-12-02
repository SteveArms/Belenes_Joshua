import { cacheLife, cacheTag } from "next/cache";

import type { ResultadoApi } from "@/types/api";

import { api, ErrorApi } from "./cliente";

const REINTENTO_TRAS_FALLO = 30;

/** Lectura pública cacheada que nunca lanza: devuelve { ok: false } si la API falla. */
export async function leerPublico<T>(
  ruta: string,
  revalidacion: number,
  etiquetas: string[] = [],
): Promise<ResultadoApi<T>> {
  "use cache";
  if (etiquetas.length) cacheTag(...etiquetas);
  try {
    const datos = await api.get<T>(ruta, {
      renovarSesion: false,
      redirigirAlLogin: false,
      // Sin las etiquetas, revalidateTag no alcanza la caché de fetch y vuelve el dato viejo.
      next: etiquetas.length ? { revalidate: revalidacion, tags: etiquetas } : { revalidate: revalidacion },
    });
    cacheLife({ revalidate: revalidacion });
    return { ok: true, datos };
  } catch (error) {
    cacheLife({ revalidate: Math.min(revalidacion, REINTENTO_TRAS_FALLO) });
    if (error instanceof ErrorApi) {
      return { ok: false, error: error.codigo, estadoHttp: error.estadoHttp };
    }
    return { ok: false, error: "error_desconocido", estadoHttp: 0 };
  }
}
