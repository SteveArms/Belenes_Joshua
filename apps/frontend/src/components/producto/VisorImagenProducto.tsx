"use client";

import { useRef, useState, type PointerEvent } from "react";

import { IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import type { ImagenProducto } from "@/types/catalogo";

interface PropsVisorImagenProducto {
  imagen: ImagenProducto | null;
}

export function VisorImagenProducto({ imagen }: PropsVisorImagenProducto) {
  const [zoomActivo, setZoomActivo] = useState(false);
  const [zoomUsado, setZoomUsado] = useState(false);
  const lienzo = useRef<HTMLDivElement>(null);

  function seguirCursor(evento: PointerEvent<HTMLDivElement>) {
    if (evento.pointerType !== "mouse" || !lienzo.current) {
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
    <div className="min-w-0 lg:sticky lg:top-26 lg:w-[clamp(20rem,calc((100dvh-12rem)*4/5),40rem)] lg:self-start">
      <div
        onPointerMove={imagen ? seguirCursor : undefined}
        onPointerLeave={() => setZoomActivo(false)}
        className={`relative aspect-[4/5] overflow-hidden rounded-lg bg-crema shadow-tarjeta ${imagen ? "cursor-zoom-in" : ""}`}
      >
        {imagen ? (
          <div
            ref={lienzo}
            className={`absolute inset-0 motion-safe:transition-[scale] motion-safe:duration-150 motion-safe:ease-out ${zoomActivo ? "scale-250" : "scale-100"}`}
          >
            <ImagenCloudinary
              src={imagen.url}
              alt={imagen.texto_alternativo}
              fill
              loading="eager"
              fetchPriority="high"
              sizes="(min-width: 1024px) 40rem, 100vw"
              className="object-cover"
            />
            {zoomUsado ? (
              <ImagenCloudinary
                src={imagen.url}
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
      </div>
    </div>
  );
}
