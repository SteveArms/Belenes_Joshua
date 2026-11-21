import type { ImagenPanel } from "@/types/panel";

export const TIPOS_IMAGEN = ["image/jpeg", "image/png", "image/webp"];
export const TAMANO_MAXIMO = 5 * 1024 * 1024;

export interface ImagenFormulario {
  clave: string;
  /** null: aún no se sube. */
  id: number | null;
  /** URL de Cloudinary o vista previa local (blob:). */
  url: string;
  archivo: File | null;
  texto: string;
  textoGuardado: string;
  /** 0 a 1 mientras se sube. */
  progreso: number | null;
  error: string | null;
}

export function desdeApi(imagenes: ImagenPanel[]): ImagenFormulario[] {
  return [...imagenes]
    .sort((a, b) => a.orden - b.orden || a.id - b.id)
    .map((imagen) => ({
      clave: `img-${imagen.id}`,
      id: imagen.id,
      url: imagen.url,
      archivo: null,
      texto: imagen.texto_alternativo,
      textoGuardado: imagen.texto_alternativo,
      progreso: null,
      error: null,
    }));
}

/** Motivo por el que no se acepta un archivo, o null si vale. */
export function rechazoArchivo(archivo: File): string | null {
  if (!TIPOS_IMAGEN.includes(archivo.type)) return `«${archivo.name}» no es JPG, PNG ni WEBP.`;
  if (archivo.size > TAMANO_MAXIMO) return `«${archivo.name}» pesa más de 5 MB.`;
  return null;
}

export function hayCambiosEnImagenes(
  imagenes: ImagenFormulario[],
  principal: string | null,
  guardadas: ImagenPanel[],
) {
  const original = desdeApi(guardadas);
  const principalGuardada = guardadas.find((imagen) => imagen.es_principal);
  return (
    imagenes.some((imagen) => imagen.id === null || imagen.texto.trim() !== imagen.textoGuardado) ||
    imagenes.map((i) => i.id).join() !== original.map((i) => i.id).join() ||
    (principal ?? null) !== (principalGuardada ? `img-${principalGuardada.id}` : null)
  );
}
