import type { ImagenPanel } from "@/types/panel";

export const TIPOS_IMAGEN = ["image/jpeg", "image/png", "image/webp"];
export const TAMANO_MAXIMO = 5 * 1024 * 1024;

export interface ImagenFormulario {
  /** URL de Cloudinary o vista previa local (blob:). */
  url: string;
  /** null: es la imagen ya guardada. */
  archivo: File | null;
  texto: string;
  textoGuardado: string;
  /** 0 a 1 mientras se sube. */
  progreso: number | null;
  error: string | null;
}

export function desdeApi(imagen: ImagenPanel | null): ImagenFormulario | null {
  if (!imagen) return null;
  return {
    url: imagen.url,
    archivo: null,
    texto: imagen.texto_alternativo,
    textoGuardado: imagen.texto_alternativo,
    progreso: null,
    error: null,
  };
}

/** Motivo por el que no se acepta un archivo, o null si vale. */
export function rechazoArchivo(archivo: File): string | null {
  if (!TIPOS_IMAGEN.includes(archivo.type)) return `«${archivo.name}» no es JPG, PNG ni WEBP.`;
  if (archivo.size > TAMANO_MAXIMO) return `«${archivo.name}» pesa más de 5 MB.`;
  return null;
}

export function hayCambiosEnImagen(imagen: ImagenFormulario | null) {
  return imagen !== null && (imagen.archivo !== null || imagen.texto.trim() !== imagen.textoGuardado);
}
