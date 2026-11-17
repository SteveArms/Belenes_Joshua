"use client";

import { useId } from "react";

import { Badge } from "@/components/ui/Badge";
import { useVarianteElegida } from "@/lib/catalogo/useVarianteElegida";
import { estaAgotada, type MapaDisponibilidad, tieneTamanos } from "@/lib/catalogo/variantes";
import { formatearMedida, formatearPrecio } from "@/lib/formato";
import type { Variante } from "@/types/catalogo";

interface PropsPanel {
  variantes: Variante[];
  seleccionada: Variante;
  disponibilidad: MapaDisponibilidad;
  alElegir?: (variante: Variante) => void;
}

export function medidas({ alto_cm: alto, ancho_cm: ancho }: Variante) {
  if (alto && ancho) return `${formatearMedida(alto)} × ${formatearMedida(ancho)} cm`;
  if (alto) return `${formatearMedida(alto)} cm de alto`;
  if (ancho) return `${formatearMedida(ancho)} cm de ancho`;
  return null;
}

export function PanelPrecio({ variantes, seleccionada, disponibilidad, alElegir }: PropsPanel) {
  const id = useId();
  const descuento = seleccionada.porcentaje_descuento;
  const conSelector = tieneTamanos(variantes);
  const conMedidas = variantes.some((variante) => variante.alto_cm && variante.ancho_cm);

  return (
    // En tarjetas anchas, tamaños a la izquierda y precio a la derecha.
    <div className="@container p-5 sm:p-6">
      <div className="@xl:grid @xl:grid-cols-[minmax(0,1fr)_auto] @xl:items-start @xl:gap-8">
        {conSelector ? (
          <fieldset className="mb-6 @xl:mb-0">
            <legend className="text-xs font-semibold tracking-wider text-tinta uppercase">
              Tamaño
            </legend>
            <div className="mt-3 flex flex-wrap gap-2">
              {variantes.map((variante) => {
                const medida = medidas(variante);
                const agotada = estaAgotada(variante, disponibilidad);
                return (
                  <label
                    key={variante.id}
                    className={`group relative inline-flex min-h-11 min-w-20 cursor-pointer flex-col items-center justify-center rounded-sm border px-4 py-1.5 text-center transition-[background-color,color] duration-150 not-has-checked:hover:bg-crema has-checked:bg-marino has-checked:text-blanco has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-marino ${agotada ? "border-dashed border-tinta-suave text-tinta" : "border-marino text-marino-oscuro"}`}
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
                    <span className={`text-sm font-semibold ${agotada ? "line-through" : ""}`}>
                      {variante.nombre}
                    </span>
                    {agotada ? (
                      <span className="text-xs font-semibold group-has-checked:text-crema">Agotado</span>
                    ) : medida ? (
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

        <div aria-live="polite" className={conSelector ? "@xl:min-w-56" : undefined}>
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
    </div>
  );
}

export function SelectorTamano({
  variantes,
  disponibilidad,
}: {
  variantes: Variante[];
  disponibilidad: MapaDisponibilidad;
}) {
  const { seleccionada, elegir } = useVarianteElegida(variantes, disponibilidad);
  return (
    <PanelPrecio
      variantes={variantes}
      seleccionada={seleccionada}
      disponibilidad={disponibilidad}
      alElegir={elegir}
    />
  );
}
