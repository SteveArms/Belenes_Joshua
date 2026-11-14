"use client";

import useEmblaCarousel, { type UseEmblaCarouselType } from "embla-carousel-react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { Children, type ReactNode, useCallback, useId, useSyncExternalStore } from "react";

type ApiCarrusel = NonNullable<UseEmblaCarouselType[1]>;

const EVENTOS = ["select", "reInit", "slidesInView"] as const;

// Antes de hidratar se asume todo visible para no atenuar tarjetas en el HTML del servidor.
const ESTADO_SERVIDOR = "0|0|*";

function leerEstado(api: ApiCarrusel | undefined) {
  if (!api) return ESTADO_SERVIDOR;
  return `${Number(api.canScrollPrev())}|${Number(api.canScrollNext())}|${api.slidesInView().join(",")}`;
}

interface PropsCarrusel {
  /** Nombre accesible del carrusel, p. ej. "Pesebres destacados". */
  etiqueta: string;
  children: ReactNode;
  /** Contenido a la izquierda de los botones (encabezado, enlace "Ver todos"…), alineado por abajo. */
  acciones?: ReactNode;
  /** Ancho de cada elemento por breakpoint (clases flex-basis). */
  claseElemento?: string;
}

const claseBoton =
  "inline-flex size-10 items-center justify-center rounded-full border border-transparent bg-blanco text-marino-oscuro shadow-tarjeta transition-[background-color,opacity,scale] duration-150 ease-out hover:bg-crema motion-safe:not-aria-disabled:active:scale-[0.96] aria-disabled:cursor-default aria-disabled:opacity-40 aria-disabled:hover:bg-blanco";

function prefiereSinMovimiento() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function Carrusel({
  etiqueta,
  children,
  acciones,
  claseElemento = "basis-[85%] sm:basis-1/2 lg:basis-1/4",
}: PropsCarrusel) {
  const [refVisor, api] = useEmblaCarousel({
    align: "start",
    containScroll: "trimSnaps",
    slidesToScroll: "auto",
    duration: 28,
    inViewThreshold: 0.75,
  });
  const idPista = useId();
  const elementos = Children.toArray(children);
  const suscribir = useCallback(
    (avisar: () => void) => {
      if (!api) return () => {};
      EVENTOS.forEach((evento) => api.on(evento, avisar));
      return () => EVENTOS.forEach((evento) => api.off(evento, avisar));
    },
    [api],
  );
  const estado = useSyncExternalStore(suscribir, () => leerEstado(api), () => ESTADO_SERVIDOR);
  const [retroceder, avanzar, vista] = estado.split("|");
  const puedeRetroceder = retroceder === "1";
  const puedeAvanzar = avanzar === "1";
  const enVista = vista === "*" ? null : new Set(vista.split(",").filter(Boolean).map(Number));

  return (
    <div role="region" aria-roledescription="carrusel" aria-label={etiqueta}>
      <div className="flex flex-wrap items-end justify-between gap-4">
        {acciones ?? <span />}
        {/* aria-disabled en vez de disabled: el botón no pierde el foco al llegar al extremo. */}
        {/* ms-auto: si la fila se parte en móvil, las flechas siguen en el borde final. */}
        <div className="ms-auto flex gap-2">
          <button
            type="button"
            aria-controls={idPista}
            aria-label="Ver anteriores"
            aria-disabled={!puedeRetroceder}
            onClick={() => puedeRetroceder && api?.scrollPrev(prefiereSinMovimiento())}
            className={claseBoton}
          >
            <ChevronLeft aria-hidden size={20} className="rtl:-scale-x-100" />
          </button>
          <button
            type="button"
            aria-controls={idPista}
            aria-label="Ver siguientes"
            aria-disabled={!puedeAvanzar}
            onClick={() => puedeAvanzar && api?.scrollNext(prefiereSinMovimiento())}
            className={claseBoton}
          >
            <ChevronRight aria-hidden size={20} className="rtl:-scale-x-100" />
          </button>
        </div>
      </div>

      {/* El padding vertical deja ver la sombra de las tarjetas dentro del overflow oculto.
          onDragStart evita que el arrastre nativo de enlaces e imágenes anule el de Embla. */}
      <div
        ref={refVisor}
        onDragStart={(evento) => evento.preventDefault()}
        className="mt-6 cursor-grab overflow-hidden pt-1 pb-4 active:cursor-grabbing"
      >
        <div id={idPista} className="-ms-6 flex touch-pan-y">
          {elementos.map((elemento, indice) => (
            <div
              key={indice}
              role="group"
              aria-roledescription="elemento"
              aria-label={`${indice + 1} de ${elementos.length}`}
              className={`flex min-w-0 shrink-0 grow-0 ps-6 transition-opacity duration-300 ease-out ${claseElemento} ${
                enVista && !enVista.has(indice) ? "opacity-45" : "opacity-100"
              }`}
            >
              {elemento}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
