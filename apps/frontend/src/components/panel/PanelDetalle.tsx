import type { ReactNode } from "react";

import { Etiqueta } from "./Etiqueta";

interface PropsPanelDetalle {
  /** Etiqueta dorada, p. ej. "Selección activa". */
  etiqueta: string;
  titulo?: ReactNode;
  subtitulo?: ReactNode;
  /** Insignia arriba a la derecha (estado del pedido, tipo de cliente…). */
  insignia?: ReactNode;
  /** Imagen o iniciales junto al título. */
  avatar?: ReactNode;
  /** "marino": la etiqueta va en una franja azul, como en el detalle del cliente. */
  variante?: "claro" | "marino";
  children: ReactNode;
}

/** Columna derecha con el detalle del elemento seleccionado (pedidos, clientes). */
export function PanelDetalle({
  etiqueta,
  titulo,
  subtitulo,
  insignia,
  avatar,
  variante = "claro",
  children,
}: PropsPanelDetalle) {
  const encabezado = (
    <div className="flex items-start justify-between gap-4">
      {variante === "marino" ? (
        <p className="flex items-center gap-2 text-xs font-semibold tracking-[0.15em] text-crema uppercase">
          <span aria-hidden className="text-dorado-suave">✦</span>
          {etiqueta}
        </p>
      ) : (
        <Etiqueta>{etiqueta}</Etiqueta>
      )}
      {insignia}
    </div>
  );

  return (
    <section
      aria-label={etiqueta}
      className="overflow-hidden rounded-lg border border-transparent bg-blanco shadow-tarjeta 2xl:sticky 2xl:top-24"
    >
      {variante === "marino" && <div className="luz-marino px-6 py-5 sm:px-8">{encabezado}</div>}
      <div className="flex flex-col gap-8 p-6 sm:p-8">
        {(variante === "claro" || titulo) && (
          <div>
            {variante === "claro" && encabezado}
            {titulo && (
              <div className={`flex items-start justify-between gap-4 ${variante === "claro" ? "mt-2" : ""}`}>
                <div className="min-w-0">
                  <h2 className="font-serif text-3xl leading-tight font-medium text-balance text-marino-oscuro [overflow-wrap:anywhere]">
                    {titulo}
                  </h2>
                  {subtitulo && <p className="mt-2 text-pretty text-tinta">{subtitulo}</p>}
                </div>
                {avatar}
              </div>
            )}
          </div>
        )}
        {children}
      </div>
    </section>
  );
}

/** Sección del detalle con su título en mayúsculas, p. ej. "Piezas del nacimiento". */
export function SeccionDetalle({ titulo, accion, children }: { titulo: string; accion?: ReactNode; children: ReactNode }) {
  return (
    <div>
      <div className="flex items-center justify-between gap-4">
        <h3 className="text-xs font-semibold tracking-[0.15em] text-marino-oscuro uppercase">{titulo}</h3>
        {accion}
      </div>
      <div className="mt-3">{children}</div>
    </div>
  );
}

/** Caja gris del detalle (datos del cliente, totales…). */
export function BloqueDetalle({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-md bg-crema p-5 ${className}`}>{children}</div>;
}
