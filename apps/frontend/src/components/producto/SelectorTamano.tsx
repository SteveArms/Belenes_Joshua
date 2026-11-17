"use client";

import { useSearchParams } from "next/navigation";
import { useId } from "react";

import { Badge } from "@/components/ui/Badge";
import { formatearMedida, formatearPrecio } from "@/lib/formato";
import type { Variante } from "@/types/catalogo";

const SLUG_UNICO = "unico";

interface PropsPanel {
  variantes: Variante[];
  seleccionada: Variante;
  alElegir?: (variante: Variante) => void;
}

function medidas({ alto_cm: alto, ancho_cm: ancho }: Variante) {
  if (alto && ancho) return `${formatearMedida(alto)} × ${formatearMedida(ancho)} cm`;
  if (alto) return `${formatearMedida(alto)} cm de alto`;
  if (ancho) return `${formatearMedida(ancho)} cm de ancho`;
  return null;
}

export function PanelPrecio({ variantes, seleccionada, alElegir }: PropsPanel) {
  const id = useId();
  const descuento = seleccionada.porcentaje_descuento;
  const conSelector = variantes.length > 1 || variantes[0]?.slug !== SLUG_UNICO;
  const conMedidas = variantes.some((variante) => variante.alto_cm && variante.ancho_cm);

  return (
    <div className="p-5 sm:p-6">
      {conSelector ? (
        <fieldset className="mb-6">
          <legend className="text-xs font-semibold tracking-wider text-tinta uppercase">
            Tamaño
          </legend>
          <div className="mt-3 flex flex-wrap gap-2">
            {variantes.map((variante) => {
              const medida = medidas(variante);
              return (
                <label
                  key={variante.id}
                  className="group inline-flex min-h-11 min-w-20 cursor-pointer flex-col items-center justify-center rounded-sm border border-marino px-4 py-1.5 text-center text-marino-oscuro transition-[background-color,color] duration-150 not-has-checked:hover:bg-crema has-checked:bg-marino has-checked:text-blanco has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-marino"
                >
                  <input
                    type="radio"
                    name={`${id}-tamano`}
                    value={variante.slug}
                    checked={variante.id === seleccionada.id}
                    onChange={() => alElegir?.(variante)}
                    readOnly={!alElegir}
                    className="sr-only"
                  />
                  <span className="text-sm font-semibold">{variante.nombre}</span>
                  {medida ? (
                    <span className="text-xs text-tinta tabular-nums group-has-checked:text-crema">
                      {medida}
                    </span>
                  ) : null}
                </label>
              );
            })}
          </div>
          {conMedidas ? (
            <p className="mt-2 text-xs text-tinta">Medidas aproximadas: alto × ancho.</p>
          ) : null}
        </fieldset>
      ) : null}

      <div aria-live="polite">
        <div className="flex items-start justify-between gap-4">
          <p className="text-xs font-semibold tracking-wider text-tinta uppercase">Precio</p>
          {descuento ? (
            <Badge variante="dorado" aria-hidden>
              −{descuento}&nbsp;%
            </Badge>
          ) : null}
        </div>
        <p className="mt-2 flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <span className="sr-only">
            Precio{conSelector ? ` del tamaño ${seleccionada.nombre}` : ""}:{" "}
          </span>
          <span className="font-serif text-4xl font-bold text-dorado-oscuro tabular-nums">
            {formatearPrecio(seleccionada.precio)}
          </span>
          {seleccionada.precio_anterior ? (
            <>
              <span className="sr-only">, antes </span>
              <s className="text-base text-tinta-suave tabular-nums">
                {formatearPrecio(seleccionada.precio_anterior)}
              </s>
              {descuento ? (
                <span className="sr-only">, {descuento}&nbsp;% de descuento</span>
              ) : null}
            </>
          ) : null}
        </p>
      </div>
    </div>
  );
}

export function SelectorTamano({ variantes }: { variantes: Variante[] }) {
  const parametros = useSearchParams();
  const pedido = parametros.get("tamano");
  const seleccionada = variantes.find((variante) => variante.slug === pedido) ?? variantes[0];

  function elegir(variante: Variante) {
    const url = new URL(window.location.href);
    url.searchParams.set("tamano", variante.slug);
    window.history.replaceState(window.history.state, "", url);
  }

  return <PanelPrecio variantes={variantes} seleccionada={seleccionada} alElegir={elegir} />;
}
