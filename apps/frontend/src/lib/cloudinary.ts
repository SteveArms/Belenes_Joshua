import type { ImageLoader } from "next/image";

const CLOUD_NAME = process.env.NEXT_PUBLIC_CLOUDINARY_CLOUD_NAME;
const OPTIMIZACION_DE_LA_API = "f_auto,q_auto/";

function raizCloudinary() {
  if (!CLOUD_NAME) {
    throw new Error("Falta NEXT_PUBLIC_CLOUDINARY_CLOUD_NAME en el .env.local del frontend.");
  }
  return `https://res.cloudinary.com/${CLOUD_NAME}/image/upload/`;
}

export function urlCloudinary(publicId: string, transformacion?: string) {
  const prefijo = transformacion ? `${transformacion}/` : "";
  return `${raizCloudinary()}${prefijo}${publicId}`;
}

function conTransformacion(src: string, transformacion: string) {
  const raiz = raizCloudinary();
  if (src.startsWith(raiz)) {
    const ruta = src.slice(raiz.length);
    const sinOptimizacion = ruta.startsWith(OPTIMIZACION_DE_LA_API)
      ? ruta.slice(OPTIMIZACION_DE_LA_API.length)
      : ruta;
    return urlCloudinary(sinOptimizacion, transformacion);
  }
  if (/^https?:\/\//.test(src)) {
    return src;
  }
  return urlCloudinary(src, transformacion);
}

export const cargadorCloudinary: ImageLoader = ({ src, width }) =>
  conTransformacion(src, `f_auto,q_auto,c_limit,w_${width}`);

export function urlImagenParaCompartir(src: string) {
  return conTransformacion(src, "c_fill,w_1200,h_630,f_jpg,q_auto");
}
