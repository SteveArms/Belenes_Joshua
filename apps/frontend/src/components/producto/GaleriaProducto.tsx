"use client";

import { useState } from "react";

import { IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import type { ImagenProducto } from "@/types/catalogo";

interface PropsGaleriaProducto {
  imagenes: ImagenProducto[];
}

export function GaleriaProducto({ imagenes }: PropsGaleriaProducto) {
  const [indice, setIndice] = useState(0);
  const actual = imagenes[indice];

  return (
    // En pantallas anchas el ancho sale del alto visible, para que la imagen entera quepa bajo el header.
    <div className="lg:sticky lg:top-26 lg:w-[clamp(20rem,calc((100dvh-12rem)*4/5),40rem)] lg:self-start">
      <div className="relative aspect-[4/5] overflow-hidden rounded-lg bg-crema shadow-tarjeta">
        {actual ? (
          <ImagenCloudinary
            key={actual.url}
            src={actual.url}
            alt={actual.texto_alternativo}
            fill
            loading="eager"
            fetchPriority="high"
            sizes="(min-width: 1024px) 40rem, 100vw"
            className="object-cover outline -outline-offset-1 outline-black/10"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-dorado">
            <IconoEmblema tamano={64} />
          </div>
        )}
      </div>

      {imagenes.length > 1 ? (
        <ul aria-label="Imágenes del producto" className="mt-4 grid grid-cols-4 gap-3 sm:gap-4">
          {imagenes.map((imagen, posicion) => (
            <li key={`${imagen.url}-${posicion}`}>
              <button
                type="button"
                onClick={() => setIndice(posicion)}
                aria-current={posicion === indice ? "true" : undefined}
                aria-label={`Ver imagen ${posicion + 1} de ${imagenes.length}: ${imagen.texto_alternativo}`}
                className="relative block aspect-square w-full overflow-hidden rounded-md border-2 border-transparent bg-crema transition-[border-color,opacity] duration-150 hover:opacity-90 aria-current:border-dorado"
              >
                <ImagenCloudinary
                  src={imagen.url}
                  alt=""
                  fill
                  sizes="(min-width: 1024px) 10rem, 25vw"
                  className="object-cover"
                />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}
