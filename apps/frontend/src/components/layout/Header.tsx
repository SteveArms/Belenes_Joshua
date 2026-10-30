import Link from "next/link";

import { Container } from "@/components/ui/Container";
import {
  IconoBolsa,
  IconoBuscar,
  IconoCorazon,
  IconoDestello,
  IconoUsuario,
} from "@/components/ui/Iconos";

import { MenuMovil, NavegacionEscritorio } from "./MenuPrincipal";

// Textos de marketing del diseño. El umbral de envío gratis debería venir del backend.
const ANUNCIOS = [
  "Envíos asegurados a todo el país",
  "Piezas talladas a mano con certificado artesanal",
  "Envío gratis en órdenes superiores a $150.000",
];

const reglasPlural = new Intl.PluralRules("es");

function etiquetaCarrito(cantidad: number) {
  if (cantidad === 0) return "Carrito";
  return reglasPlural.select(cantidad) === "one"
    ? `Carrito, ${cantidad} producto`
    : `Carrito, ${cantidad} productos`;
}

const claseIcono =
  "relative inline-flex size-10 items-center justify-center rounded-full text-tinta transition-colors duration-150 hover:bg-crema hover:text-marino-oscuro";

interface PropsHeader {
  /** Unidades en el carrito. Pendiente de conectar con la API de carrito. */
  cantidadCarrito?: number;
}

export function Header({ cantidadCarrito = 0 }: PropsHeader) {
  return (
    <header>
      {/* Barra de anuncios: los tres solo caben a 1280px; por debajo se muestra el primero */}
      <div className="bg-olivo-oscuro text-crema">
        <Container>
          <ul className="flex min-h-7 items-center justify-center gap-x-6 py-1 text-center text-xs font-semibold tracking-wider uppercase">
            {ANUNCIOS.map((anuncio, indice) => (
              <li
                key={anuncio}
                className={`items-center gap-2 ${indice === 0 ? "flex" : "hidden xl:flex"}`}
              >
                <IconoDestello tamano={12} className="shrink-0 text-dorado-suave" />
                {anuncio}
              </li>
            ))}
          </ul>
        </Container>
      </div>

      <div className="relative bg-blanco">
        <Container className="flex min-h-16 items-center justify-between gap-4 lg:min-h-20">
          <Link href="/" className="flex flex-col py-2 whitespace-nowrap">
            <span className="font-serif text-lg leading-none font-bold text-marino-oscuro sm:text-2xl">
              Belenes Joshua
            </span>
            {/* En móvil el subtítulo no cabe junto a las acciones */}
            <span className="mt-1.5 hidden text-xs leading-none font-semibold tracking-[0.15em] text-dorado-oscuro uppercase sm:block">
              Tradición &amp; arte sacro
            </span>
          </Link>

          <NavegacionEscritorio />

          <div className="flex items-center gap-1 sm:gap-2">
            <Link href="/catalogo" aria-label="Buscar" className={`${claseIcono} max-md:hidden`}>
              <IconoBuscar tamano={22} />
            </Link>
            <Link href="/favoritos" aria-label="Favoritos" className={`${claseIcono} max-md:hidden`}>
              <IconoCorazon tamano={22} />
            </Link>
            <Link href="/carrito" aria-label={etiquetaCarrito(cantidadCarrito)} className={claseIcono}>
              <IconoBolsa tamano={22} />
              {cantidadCarrito > 0 && (
                <span
                  aria-hidden
                  className="absolute end-0.5 top-0.5 inline-flex min-w-4.5 items-center justify-center rounded-full bg-dorado-oscuro px-1 text-[0.625rem] leading-4.5 font-bold text-blanco tabular-nums"
                >
                  {cantidadCarrito}
                </span>
              )}
            </Link>

            <span aria-hidden className="mx-2 hidden h-6 w-px bg-linea sm:block" />

            <Link
              href="/login"
              className="inline-flex min-h-10 items-center gap-3 rounded-lg text-sm font-semibold tracking-wide text-marino-oscuro uppercase"
            >
              <span className="inline-flex size-8 items-center justify-center rounded-lg bg-marino-oscuro text-blanco">
                <IconoUsuario tamano={18} />
              </span>
              <span className="sr-only sm:not-sr-only">Mi cuenta</span>
            </Link>

            <MenuMovil />
          </div>
        </Container>
      </div>
    </header>
  );
}
