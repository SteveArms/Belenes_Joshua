import type { ReactNode } from "react";

import { Etiqueta } from "./Etiqueta";

interface PropsEncabezadoPagina {
  /** Texto pequeño dorado sobre el título, p. ej. "Resumen de taller & tienda". */
  etiqueta?: ReactNode;
  titulo: string;
  descripcion?: ReactNode;
  /** Botones o información a la derecha (debajo en móvil). */
  acciones?: ReactNode;
  /** Título más grande, para las páginas de listado. */
  grande?: boolean;
  /** "✦" delante de la etiqueta. */
  destello?: boolean;
}

export function EncabezadoPagina({
  etiqueta,
  titulo,
  descripcion,
  acciones,
  grande = false,
  destello = true,
}: PropsEncabezadoPagina) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
      <div className="min-w-0">
        {etiqueta && <Etiqueta destello={destello}>{etiqueta}</Etiqueta>}
        <h1
          className={`mt-2 font-serif leading-tight font-medium tracking-[-0.01em] text-balance text-marino-oscuro ${
            grande ? "text-4xl sm:text-5xl" : "text-4xl"
          }`}
        >
          {titulo}
        </h1>
        {descripcion && <p className="mt-2 max-w-prose text-pretty text-tinta">{descripcion}</p>}
      </div>
      {acciones && <div className="flex flex-wrap items-center gap-x-6 gap-y-3">{acciones}</div>}
    </div>
  );
}
