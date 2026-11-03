import type { SVGProps } from "react";

/**
 * Iconos de línea (24×24, currentColor). Decorativos por defecto: el nombre accesible
 * lo pone el control que los contiene.
 */
type PropsIcono = SVGProps<SVGSVGElement> & { tamano?: number };

function Icono({ tamano = 20, children, ...props }: PropsIcono) {
  return (
    <svg
      aria-hidden
      width={tamano}
      height={tamano}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      {...props}
    >
      {children}
    </svg>
  );
}

export const IconoBuscar = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="11" cy="11" r="6.5" />
    <path d="m20 20-4.2-4.2" />
  </Icono>
);

export const IconoCorazon = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20Z" />
  </Icono>
);

export const IconoBolsa = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M6 8h12l-.8 11.2a1 1 0 0 1-1 .8H7.8a1 1 0 0 1-1-.8L6 8Z" />
    <path d="M9 10V7a3 3 0 0 1 6 0v3" />
  </Icono>
);

export const IconoUsuario = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="12" cy="8.5" r="3.5" />
    <path d="M5 19.5c1.2-3.3 3.8-5 7-5s5.8 1.7 7 5" />
  </Icono>
);

export const IconoChevronAbajo = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="m6 9 6 6 6-6" />
  </Icono>
);

export const IconoSalir = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M10 4H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h4" />
    <path d="m15 8 4 4-4 4M19 12H9" />
  </Icono>
);

export const IconoMenu = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 7h16M4 12h16M4 17h16" />
  </Icono>
);

export const IconoCerrar = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M6 6l12 12M18 6 6 18" />
  </Icono>
);

export const IconoFlecha = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M5 12h14M13 6l6 6-6 6" />
  </Icono>
);

export const IconoEnviar = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 5l16 7-16 7 3-7-3-7Z" />
    <path d="M7 12h6" />
  </Icono>
);

export const IconoSello = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 3l2.2 1.6 2.7-.1.8 2.6 2.2 1.6-.9 2.6.9 2.6-2.2 1.6-.8 2.6-2.7-.1L12 21l-2.2-1.6-2.7.1-.8-2.6-2.2-1.6.9-2.6-.9-2.6 2.2-1.6.8-2.6 2.7.1L12 3Z" />
    <path d="m9 12 2 2 4-4" />
  </Icono>
);

export const IconoDestello = (p: PropsIcono) => (
  <Icono {...p} fill="currentColor" stroke="none">
    <path d="M12 2.5c.5 4.6 2.4 6.6 7 7-4.6.5-6.5 2.4-7 7-.5-4.6-2.4-6.5-7-7 4.6-.4 6.5-2.4 7-7Z" />
  </Icono>
);
