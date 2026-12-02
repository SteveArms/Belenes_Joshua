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

export const IconoChevronIzquierda = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="m15 6-6 6 6 6" />
  </Icono>
);

export const IconoChevronDerecha = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="m9 6 6 6-6 6" />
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

export const IconoCorreo = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="3.5" y="5.5" width="17" height="13" rx="1.5" />
    <path d="m4 7 8 6 8-6" />
  </Icono>
);

export const IconoCandado = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="5" y="10.5" width="14" height="9.5" rx="1.5" />
    <path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" />
  </Icono>
);

export const IconoOjo = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z" />
    <circle cx="12" cy="12" r="3" />
  </Icono>
);

export const IconoOjoTachado = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M10.6 5.6A9.8 9.8 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a17 17 0 0 1-2.6 3.4M6.4 6.9C3.9 8.6 2.5 12 2.5 12S6 18.5 12 18.5a9.3 9.3 0 0 0 4.7-1.3" />
    <path d="M9.9 9.9a3 3 0 0 0 4.2 4.2" />
    <path d="m4 4 16 16" />
  </Icono>
);

export const IconoUsuarioMas = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="10" cy="8.5" r="3.5" />
    <path d="M3.5 19.5c1.1-3.2 3.5-5 6.5-5 1.6 0 3 .5 4.1 1.4" />
    <path d="M18 14v6M15 17h6" />
  </Icono>
);

export const IconoEmblema = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="8.5" />
    <path d="m12 7.5 1.3 2.8 3 .3-2.3 2 .7 3-2.7-1.6-2.7 1.6.7-3-2.3-2 3-.3L12 7.5Z" />
  </Icono>
);

export const IconoEscudo = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 3.5 5 6v5.5c0 4.4 3 7.6 7 9 4-1.4 7-4.6 7-9V6l-7-2.5Z" />
    <path d="m9 12 2 2 4-4" />
  </Icono>
);

export const IconoInsignia = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="12" cy="9.5" r="5.5" />
    <path d="m8.5 13.8-1.5 6.7 5-2.5 5 2.5-1.5-6.7" />
  </Icono>
);

export const IconoEtiqueta = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 4h7.5l8.5 8.5-7.5 7.5L4 11.5V4Z" />
    <circle cx="8.5" cy="8.5" r="1.5" />
  </Icono>
);

export const IconoCampana = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 1.5h-15L6 16.5Z" />
    <path d="M10 20.5a2 2 0 0 0 4 0" />
  </Icono>
);

export const IconoCamion = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M3 6.5h11v10H3zM14 10h3.5l3 3v3.5H14" />
    <circle cx="7" cy="17.5" r="1.75" />
    <circle cx="17" cy="17.5" r="1.75" />
  </Icono>
);

export const IconoAlerta = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 7.5v5" />
    <path d="M12 16.25v.01" />
  </Icono>
);

/** Indicador de carga: solo gira si el usuario no pidió reducir el movimiento. */
export const IconoCargando = ({ className = "", ...p }: PropsIcono) => (
  <Icono {...p} className={`motion-safe:animate-spin ${className}`}>
    <path d="M12 3.5a8.5 8.5 0 1 0 8.5 8.5" />
  </Icono>
);

export const IconoCheckCirculo = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="9" />
    <path d="m8.5 12.5 2.5 2.5 4.5-5" />
  </Icono>
);

export const IconoLapiz = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4Z" />
    <path d="m13.5 6.5 4 4" />
  </Icono>
);

export const IconoPapelera = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4.5 7h15M9.5 7V4.5h5V7M6.5 7l.8 12a1 1 0 0 0 1 1h7.4a1 1 0 0 0 1-1l.8-12" />
    <path d="M10 11v5M14 11v5" />
  </Icono>
);

export const IconoCasa = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 10.5 12 4l8 6.5V20H4v-9.5Z" />
    <path d="M10 20v-5.5h4V20" />
  </Icono>
);

export const IconoMas = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 5v14M5 12h14" />
  </Icono>
);

export const IconoPaquete = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 7.5 12 4l8 3.5v9L12 20l-8-3.5v-9Z" />
    <path d="m4 7.5 8 3.5 8-3.5M12 11v9" />
  </Icono>
);

export const IconoPin = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 20.5s-6.5-5.6-6.5-10.5a6.5 6.5 0 0 1 13 0c0 4.9-6.5 10.5-6.5 10.5Z" />
    <circle cx="12" cy="10" r="2.5" />
  </Icono>
);

export const IconoTelefono = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="7" y="3" width="10" height="18" rx="2" />
    <path d="M11 18h2" />
  </Icono>
);

export const IconoHoja = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14Z" />
    <path d="M5 19 13 11" />
  </Icono>
);

/** Logotipo de WhatsApp, relleno con currentColor. */
export const IconoWhatsapp = ({ tamano = 20, ...p }: PropsIcono) => (
  <svg aria-hidden width={tamano} height={tamano} viewBox="0 0 24 24" fill="currentColor" {...p}>
    <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z" />
  </svg>
);

// Marcas en trazo de línea: lucide-react ya no incluye logotipos.
export const IconoFacebook = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M17 3h-2.5A4.5 4.5 0 0 0 10 7.5V10H7v4h3v7h4v-7h3l.5-4H14V7.5a1 1 0 0 1 1-1h2Z" />
  </Icono>
);

export const IconoInstagram = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="3" y="3" width="18" height="18" rx="5" />
    <circle cx="12" cy="12" r="4" />
    <path d="M17.5 6.5h.01" />
  </Icono>
);

export const IconoTiktok = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5" />
    <path d="M14 3c.4 2.8 2.3 4.6 5 5" />
  </Icono>
);

export const IconoCalendario = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="4" y="5.5" width="16" height="14.5" rx="2" />
    <path d="M4 10h16M8.5 3.5v4M15.5 3.5v4" />
  </Icono>
);

export const IconoRecibo = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M6 3.5h12v17l-2-1.3-2 1.3-2-1.3-2 1.3-2-1.3-2 1.3v-17Z" />
    <path d="M9 8h6M9 11.5h6M9 15h3.5" />
  </Icono>
);

export const IconoArchivo = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="3.5" y="4" width="17" height="4.5" rx="1" />
    <path d="M5 8.5V19a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8.5M10 12.5h4" />
  </Icono>
);

export const IconoAlmacen = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M3.5 20V9l8.5-5 8.5 5v11" />
    <path d="M7 20v-8h10v8M7 15h10" />
  </Icono>
);

export const IconoUsuarios = (p: PropsIcono) => (
  <Icono {...p}>
    <circle cx="9" cy="8.5" r="3.5" />
    <path d="M2.5 19.5c.6-3.3 3.3-5.5 6.5-5.5s5.9 2.2 6.5 5.5" />
    <path d="M15.5 5.2a3.5 3.5 0 0 1 0 6.6M18 14.4c1.9.8 3.2 2.6 3.5 5.1" />
  </Icono>
);

export const IconoTienda = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 9.5V20h16V9.5" />
    <path d="M3 9.5 4.5 4h15L21 9.5a2.5 2.5 0 0 1-4.5 1.5 2.5 2.5 0 0 1-4.5 0 2.5 2.5 0 0 1-4.5 0A2.5 2.5 0 0 1 3 9.5Z" />
    <path d="M10 20v-5h4v5" />
  </Icono>
);

export const IconoMensaje = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 5h16v11H8l-4 3.5V5Z" />
    <path d="M8 9h8M8 12.5h5" />
  </Icono>
);

export const IconoActualizar = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3" />
    <path d="M19.5 4.5v4h-4" />
  </Icono>
);

export const IconoBilletes = (p: PropsIcono) => (
  <Icono {...p}>
    <rect x="3" y="6.5" width="18" height="11" rx="1.5" />
    <circle cx="12" cy="12" r="2.5" />
    <path d="M6.5 9.5v.01M17.5 14.5v.01" />
  </Icono>
);

export const IconoTendencia = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="m3.5 16.5 6-6 4 4 7-7" />
    <path d="M15.5 7.5h5v5" />
  </Icono>
);

export const IconoFiltros = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M4 7h9M17 7h3M4 17h3M11 17h9" />
    <circle cx="15" cy="7" r="2" />
    <circle cx="9" cy="17" r="2" />
  </Icono>
);

export const IconoFormas = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="m12 3.5 4 6.5H8l4-6.5Z" />
    <rect x="4" y="13.5" width="6.5" height="6.5" rx="1" />
    <circle cx="16.75" cy="16.75" r="3.25" />
  </Icono>
);

export const IconoSubir = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M7 18.5a4.5 4.5 0 0 1-.6-8.96 6 6 0 0 1 11.6 1.46A3.75 3.75 0 0 1 17.5 18.5" />
    <path d="M12 12.5v7M9 15l3-3 3 3" />
  </Icono>
);

export const IconoFlechaArriba = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 19V5M6 11l6-6 6 6" />
  </Icono>
);

export const IconoFlechaAbajo = (p: PropsIcono) => (
  <Icono {...p}>
    <path d="M12 5v14M6 13l6 6 6-6" />
  </Icono>
);
