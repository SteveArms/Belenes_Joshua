"use client";

import { useEffect, useId, useRef, type ReactNode } from "react";

import { IconoCerrar } from "./Iconos";

interface PropsDialogo {
  abierto: boolean;
  alCerrar: () => void;
  titulo: string;
  descripcion?: string;
  children: ReactNode;
}

const ENFOCABLES = "input:not([type=hidden]), select, textarea, button, [href], [tabindex='0']";

/**
 * Diálogo modal sobre <dialog> nativo: showModal() deja el fondo inerte y cierra con Escape.
 * Al abrirse enfoca el control con `data-autofocus` o, si no hay, el primero del contenido.
 */
export function Dialogo({ abierto, alCerrar, titulo, descripcion, children }: PropsDialogo) {
  const dialogo = useRef<HTMLDialogElement>(null);
  const disparador = useRef<HTMLElement | null>(null);
  const contenido = useRef<HTMLDivElement>(null);
  const id = useId();

  useEffect(() => {
    const elemento = dialogo.current;
    if (!elemento) return;
    if (abierto && !elemento.open) {
      disparador.current = document.activeElement as HTMLElement | null;
      elemento.showModal();
      const destino =
        contenido.current?.querySelector<HTMLElement>("[data-autofocus]") ??
        contenido.current?.querySelector<HTMLElement>(ENFOCABLES);
      destino?.focus();
    } else if (!abierto && elemento.open) {
      elemento.close();
    }
  }, [abierto]);

  function alCerrarDialogo() {
    alCerrar();
    // Si el disparador desapareció (p. ej. se borró la tarjeta), el navegador decide.
    if (disparador.current?.isConnected) disparador.current.focus();
  }

  return (
    <dialog
      ref={dialogo}
      aria-labelledby={`${id}-titulo`}
      aria-describedby={descripcion ? `${id}-descripcion` : undefined}
      onClose={alCerrarDialogo}
      onClick={(evento) => {
        if (evento.target === evento.currentTarget) dialogo.current?.close();
      }}
      className="m-auto max-h-[calc(100dvh-2rem)] w-[min(100%-2rem,34rem)] overflow-y-auto overscroll-contain rounded-lg border border-transparent bg-blanco text-tinta shadow-tarjeta backdrop:bg-marino-oscuro/50"
    >
      <div className="p-6 sm:p-8">
        <div className="flex items-start justify-between gap-4">
          <h2
            id={`${id}-titulo`}
            className="font-serif text-2xl leading-tight font-bold text-balance text-marino-oscuro"
          >
            {titulo}
          </h2>
          <button
            type="button"
            aria-label="Cerrar diálogo"
            onClick={() => dialogo.current?.close()}
            className="-me-2 -mt-1 inline-flex size-10 shrink-0 items-center justify-center rounded-full text-tinta transition-colors duration-150 hover:bg-crema"
          >
            <IconoCerrar tamano={20} />
          </button>
        </div>
        {descripcion && (
          <p id={`${id}-descripcion`} className="mt-2 text-pretty">
            {descripcion}
          </p>
        )}
        <div ref={contenido} className="mt-6">
          {children}
        </div>
      </div>
    </dialog>
  );
}
