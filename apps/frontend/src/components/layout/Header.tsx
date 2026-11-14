import Image from "next/image";
import Link from "next/link";
import { Suspense } from "react";

import { Container } from "@/components/ui/Container";
import {
  IconoBolsa,
  IconoBuscar,
  IconoCorazon,
} from "@/components/ui/Iconos";

import { MenuCuenta } from "./MenuCuenta";
import { EnlacesEscritorio, MenuMovil, NavegacionEscritorio } from "./MenuPrincipal";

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
    // Al 85 % de opacidad el texto mantiene 4.5:1 aunque pase el footer oscuro por detrás.
    <header className="sticky top-0 z-40">
      <div className="relative border-b border-linea/60 bg-blanco/85 backdrop-blur-md">
        <Container className="flex min-h-16 items-center justify-between gap-4 lg:min-h-20">
          <Link href="/" className="flex items-center gap-2 py-2 whitespace-nowrap">
            {/* Decorativo: el nombre del enlace lo da el texto de al lado */}
            <Image
              src="/logo.png"
              alt=""
              width={64}
              height={64}
              loading="eager"
              className="size-12 shrink-0 lg:size-16"
            />
            <span className="flex flex-col">
              <span className="font-serif text-lg leading-none font-bold text-marino-oscuro sm:text-2xl">
                Belenes Joshua
              </span>
              {/* En móvil el subtítulo no cabe junto a las acciones */}
              <span className="mt-1.5 hidden text-xs leading-none font-semibold tracking-[0.15em] text-dorado-oscuro uppercase sm:block">
                Pesebres &amp; arte arequipeño
              </span>
            </span>
          </Link>

          <Suspense fallback={<EnlacesEscritorio ruta="" />}>
            <NavegacionEscritorio />
          </Suspense>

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

            <Suspense fallback={<span className="inline-flex size-10" />}>
              <MenuCuenta />
            </Suspense>

            <Suspense fallback={<span className="inline-flex size-10 lg:hidden" />}>
              <MenuMovil />
            </Suspense>
          </div>
        </Container>
      </div>
    </header>
  );
}
