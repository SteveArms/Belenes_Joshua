import type { Metadata } from "next";
import Link from "next/link";

import { PlantillaTienda } from "@/components/layout/PlantillaTienda";
import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { IconoEmblema } from "@/components/ui/Iconos";

export const metadata: Metadata = {
  title: "Página no encontrada",
};

// Se muestra fuera del layout de la tienda, así que trae su propia cabecera y pie.
export default function NoEncontrado() {
  return (
    <PlantillaTienda>
      <section className="luz-vela py-20 sm:py-28">
        <Container className="flex flex-col items-center text-center">
          <span className="flex size-16 items-center justify-center rounded-full bg-blanco text-dorado shadow-tarjeta">
            <IconoEmblema tamano={32} />
          </span>
          <p className="mt-6 text-xs font-semibold tracking-[0.2em] text-dorado-oscuro uppercase">
            Error 404
          </p>
          <h1 className="mt-3 max-w-xl font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro sm:text-4xl">
            No encontramos lo que buscabas
          </h1>
          <p className="mt-4 max-w-md text-pretty text-tinta">
            Puede que el producto ya no esté disponible o que el enlace haya cambiado. En el catálogo
            encontrarás todas nuestras piezas artesanales.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link href="/catalogo" className={clasesBoton()}>
              Volver al catálogo
            </Link>
            <Link href="/" className={clasesBoton({ variante: "outline" })}>
              Ir al inicio
            </Link>
          </div>
        </Container>
      </section>
    </PlantillaTienda>
  );
}
