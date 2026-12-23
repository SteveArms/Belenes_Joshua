import type { ConfiguracionTienda } from "@/types/facturacion";

export const CIUDAD = "Arequipa, Perú";
const MENSAJE_WHATSAPP = "Hola, tengo una consulta sobre sus pesebres";

export function enlaceWhatsapp(numero: string) {
  return numero ? `https://wa.me/${numero}?text=${encodeURIComponent(MENSAJE_WHATSAPP)}` : null;
}

export function enlaceTelefono(telefono: string) {
  return `tel:${telefono.replace(/[^\d+]/g, "")}`;
}

export function enlaceGoogleMaps({
  url_google_maps,
  direccion_local,
}: Pick<ConfiguracionTienda, "url_google_maps" | "direccion_local">) {
  if (url_google_maps) return url_google_maps;
  if (!direccion_local) return null;
  const consulta = `${direccion_local}, ${CIUDAD}`;
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(consulta)}`;
}

export function redesSociales(configuracion: ConfiguracionTienda) {
  const redes = [
    { nombre: "Facebook", url: configuracion.url_facebook },
    { nombre: "Instagram", url: configuracion.url_instagram },
    { nombre: "TikTok", url: configuracion.url_tiktok },
  ] as const;
  return redes.filter((red) => red.url);
}
