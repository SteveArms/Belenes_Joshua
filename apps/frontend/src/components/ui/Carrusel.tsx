"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";
import { Children, type ReactNode, useCallback, useEffect, useId, useRef, useState } from "react";

interface PropsCarrusel {
  /** Nombre accesible del carrusel, p. ej. "Pesebres destacados". */
  etiqueta: string;
  children: ReactNode;
  /** Contenido a la izquierda de los botones, como un enlace "Ver todos". */
  acciones?: ReactNode;
  /** Ancho de cada elemento por breakpoint (clases flex-basis). */
  claseElemento?: string;
}

const claseBoton =
  "inline-flex size-10 items-center justify-center rounded-full border border-transparent bg-blanco text-marino-oscuro shadow-tarjeta transition-[background-color,opacity] duration-150 hover:bg-crema aria-disabled:cursor-default aria-disabled:opacity-40 aria-disabled:hover:bg-blanco";

export function Carrusel({
  etiqueta,
  children,
  acciones,
  claseElemento = "basis-[85%] sm:basis-[calc((100%-1.5rem)/2)] lg:basis-[calc((100%-4.5rem)/4)]",
}: PropsCarrusel) {
  const pista = useRef<HTMLDivElement>(null);
  const idPista = useId();
  const [puedeRetroceder, setPuedeRetroceder] = useState(false);
  const [puedeAvanzar, setPuedeAvanzar] = useState(false);
  const elementos = Children.toArray(children);

  const actualizar = useCallback(() => {
    const el = pista.current;
    if (!el) return;
    setPuedeRetroceder(el.scrollLeft > 1);
    setPuedeAvanzar(el.scrollLeft + el.clientWidth < el.scrollWidth - 1);
  }, []);

  useEffect(() => {
    const el = pista.current;
    if (!el) return;
    actualizar();
    const observador = new ResizeObserver(actualizar);
    observador.observe(el);
    el.addEventListener("scroll", actualizar, { passive: true });
    return () => {
      observador.disconnect();
      el.removeEventListener("scroll", actualizar);
    };
  }, [actualizar]);

  function desplazar(sentido: 1 | -1) {
    const el = pista.current;
    if (!el) return;
    const sinMovimiento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollBy({ left: sentido * el.clientWidth, behavior: sinMovimiento ? "auto" : "smooth" });
  }

  return (
    <div role="region" aria-roledescription="carrusel" aria-label={etiqueta}>
      <div className="flex flex-wrap items-center justify-between gap-4">
        {acciones ?? <span />}
        {/* aria-disabled en vez de disabled: el botón no pierde el foco al llegar al extremo. */}
        <div className="flex gap-2">
          <button
            type="button"
            aria-controls={idPista}
            aria-label="Ver anteriores"
            aria-disabled={!puedeRetroceder}
            onClick={() => puedeRetroceder && desplazar(-1)}
            className={claseBoton}
          >
            <ChevronLeft aria-hidden size={20} className="rtl:-scale-x-100" />
          </button>
          <button
            type="button"
            aria-controls={idPista}
            aria-label="Ver siguientes"
            aria-disabled={!puedeAvanzar}
            onClick={() => puedeAvanzar && desplazar(1)}
            className={claseBoton}
          >
            <ChevronRight aria-hidden size={20} className="rtl:-scale-x-100" />
          </button>
        </div>
      </div>

      <div
        ref={pista}
        id={idPista}
        className="-mx-4 mt-6 flex snap-x snap-mandatory scroll-px-4 gap-6 overflow-x-auto overscroll-x-contain px-4 pt-1 pb-4 [scrollbar-width:none] sm:-mx-6 sm:scroll-px-6 sm:px-6 [&::-webkit-scrollbar]:hidden"
      >
        {elementos.map((elemento, indice) => (
          <div
            key={indice}
            role="group"
            aria-roledescription="elemento"
            aria-label={`${indice + 1} de ${elementos.length}`}
            className={`flex shrink-0 snap-start ${claseElemento}`}
          >
            {elemento}
          </div>
        ))}
      </div>
    </div>
  );
}
