import { Quote } from "lucide-react";

import { Container } from "@/components/ui/Container";

const CITA =
  "Armar el nacimiento en el Perú es reunir a abuelos, padres e hijos entre el aroma a musgo y las casitas iluminadas; es construir con nuestras propias manos el pueblito donde el Niño Jesús encuentra su hogar.";
const AUTOR = "Maestros Artesanos de Belenes Joshua";
const DETALLE_AUTOR = "Taller artesanal de pesebres & casas navideñas • Arequipa, Perú";

export function Testimonio() {
  return (
    <section aria-label="Palabras de nuestro taller" className="bg-blanco/50 pt-16 pb-8 sm:pt-20">
      <Container>
        <figure className="mx-auto flex max-w-3xl flex-col items-center text-center">
          <span className="flex size-12 items-center justify-center rounded-full bg-dorado-suave/40 text-dorado-oscuro">
            <Quote aria-hidden size={20} fill="currentColor" strokeWidth={0} />
          </span>
          <blockquote className="mt-6 font-serif text-2xl leading-snug text-balance text-marino italic sm:text-3xl">
            <p>“{CITA}”</p>
          </blockquote>
          <figcaption className="mt-8 flex items-center gap-3 text-start">
            <span
              aria-hidden
              className="flex size-10 shrink-0 items-center justify-center rounded-full bg-dorado-oscuro font-serif text-base font-bold text-blanco"
            >
              BJ
            </span>
            <span>
              <span className="block font-serif text-sm font-bold text-marino-oscuro">{AUTOR}</span>
              <span className="block text-xs text-dorado-oscuro">{DETALLE_AUTOR}</span>
            </span>
          </figcaption>
        </figure>
      </Container>
    </section>
  );
}
