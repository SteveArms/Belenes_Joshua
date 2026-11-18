"use client";

import { useEffect, useRef, useState, type PointerEvent } from "react";

import { IconoChevronDerecha, IconoChevronIzquierda, IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import type { ImagenProducto } from "@/types/catalogo";

interface PropsGaleriaProducto {
  imagenes: ImagenProducto[];
}

const clasesFlecha =
  "absolute top-1/2 z-10 inline-flex size-10 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-transparent bg-blanco/90 text-marino-oscuro shadow-tarjeta transition-[background-color,scale] duration-150 ease-out hover:bg-blanco focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-marino motion-safe:active:scale-[0.96]";

export function GaleriaProducto({ imagenes }: PropsGaleriaProducto) {
  const [indice, setIndice] = useState(0);
  const [zoomActivo, setZoomActivo] = useState(false);
  const [zoomUsado, setZoomUsado] = useState(false);
  const lienzo = useRef<HTMLDivElement>(null);
  const miniaturas = useRef<HTMLUListElement>(null);
  const actual = imagenes[indice];
  const varias = imagenes.length > 1;

  useEffect(() => {
    const lista = miniaturas.current;
    const elegida = lista?.children[indice] as HTMLElement | undefined;
    if (!lista || !elegida) return;
    const suave = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const vertical = lista.scrollHeight > lista.clientHeight;
    lista.scrollTo({
      top: vertical ? elegida.offsetTop - (lista.clientHeight - elegida.offsetHeight) / 2 : 0,
      left: vertical ? 0 : elegida.offsetLeft - (lista.clientWidth - elegida.offsetWidth) / 2,
      behavior: suave ? "smooth" : "auto",
    });
  }, [indice]);

  function mover(paso: number) {
    setIndice((previo) => (previo + paso + imagenes.length) % imagenes.length);
  }

  function seguirCursor(evento: PointerEvent<HTMLDivElement>) {
    const sobreControl = (evento.target as Element).closest("button");
    if (evento.pointerType !== "mouse" || sobreControl || !lienzo.current) {
      setZoomActivo(false);
      return;
    }
    const caja = evento.currentTarget.getBoundingClientRect();
    const x = ((evento.clientX - caja.left) / caja.width) * 100;
    const y = ((evento.clientY - caja.top) / caja.height) * 100;
    lienzo.current.style.transformOrigin = `${x}% ${y}%`;
    setZoomActivo(true);
    setZoomUsado(true);
  }

  return (
    <div className="flex min-w-0 flex-col gap-3 lg:sticky lg:top-26 lg:flex-row lg:gap-4 lg:self-start">
      <div className="lg:w-[clamp(20rem,calc((100dvh-12rem)*4/5),40rem)]">
        <div
          onPointerMove={seguirCursor}
          onPointerLeave={() => setZoomActivo(false)}
          className={`relative aspect-[4/5] overflow-hidden rounded-lg bg-crema shadow-tarjeta ${actual ? "cursor-zoom-in" : ""}`}
        >
          {actual ? (
            <div
              ref={lienzo}
              className={`absolute inset-0 motion-safe:transition-[scale] motion-safe:duration-150 motion-safe:ease-out ${zoomActivo ? "scale-250" : "scale-100"}`}
            >
              <ImagenCloudinary
                key={actual.url}
                src={actual.url}
                alt={actual.texto_alternativo}
                fill
                loading="eager"
                fetchPriority="high"
                sizes="(min-width: 1024px) 40rem, 100vw"
                className="object-cover"
              />
              {zoomUsado ? (
                <ImagenCloudinary
                  key={`zoom-${actual.url}`}
                  src={actual.url}
                  alt=""
                  aria-hidden
                  fill
                  sizes="(min-width: 1024px) 100rem, 250vw"
                  className={`object-cover transition-opacity duration-150 ${zoomActivo ? "opacity-100" : "opacity-0"}`}
                />
              ) : null}
            </div>
          ) : (
            <div className="flex size-full items-center justify-center text-dorado">
              <IconoEmblema tamano={64} />
            </div>
          )}

          <div
            aria-hidden
            className="pointer-events-none absolute inset-0 rounded-lg outline -outline-offset-1 outline-black/10"
          />

          {varias ? (
            <>
              <button
                type="button"
                onClick={() => mover(-1)}
                aria-label="Imagen anterior"
                className={`${clasesFlecha} left-3`}
              >
                <IconoChevronIzquierda tamano={22} />
              </button>
              <button
                type="button"
                onClick={() => mover(1)}
                aria-label="Imagen siguiente"
                className={`${clasesFlecha} right-3`}
              >
                <IconoChevronDerecha tamano={22} />
              </button>
            </>
          ) : null}
        </div>
      </div>

      {varias ? (
        <div className="relative lg:order-first lg:w-20 lg:shrink-0">
          <ul
            ref={miniaturas}
            aria-label="Imágenes del producto"
            className="relative flex gap-3 [scrollbar-width:none] overflow-x-auto overscroll-x-contain py-0.5 lg:absolute lg:inset-0 lg:flex-col lg:overflow-x-hidden lg:overflow-y-auto lg:overscroll-y-contain lg:px-0.5 lg:py-0"
          >
            {imagenes.map((imagen, posicion) => (
              <li key={`${imagen.url}-${posicion}`} className="w-18 shrink-0 lg:w-full">
                <button
                  type="button"
                  onClick={() => setIndice(posicion)}
                  aria-current={posicion === indice ? "true" : undefined}
                  aria-label={`Ver imagen ${posicion + 1} de ${imagenes.length}: ${imagen.texto_alternativo}`}
                  className="relative block aspect-square w-full cursor-pointer overflow-hidden rounded-md border-2 border-transparent bg-crema transition-[border-color,opacity] duration-150 hover:opacity-90 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-marino aria-current:border-dorado"
                >
                  <ImagenCloudinary
                    src={imagen.url}
                    alt=""
                    fill
                    loading="eager"
                    sizes="5rem"
                    className="object-cover"
                  />
                </button>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {varias ? (
        <p role="status" className="sr-only">
          {`Imagen ${indice + 1} de ${imagenes.length}`}
        </p>
      ) : null}
    </div>
  );
}
