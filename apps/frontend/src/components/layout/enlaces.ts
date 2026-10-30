/** Menú principal del sitio (compartido por la navegación de escritorio y la móvil). */
export const ENLACES_PRINCIPALES = [
  { href: "/", etiqueta: "Inicio" },
  { href: "/catalogo", etiqueta: "Catálogo" },
  { href: "/nosotros", etiqueta: "Nosotros" },
  { href: "/contacto", etiqueta: "Contacto" },
] as const;

export function esRutaActiva(rutaActual: string, href: string) {
  return href === "/"
    ? rutaActual === "/"
    : rutaActual === href || rutaActual.startsWith(`${href}/`);
}
