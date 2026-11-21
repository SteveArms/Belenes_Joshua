"use client";

import type { ReactNode } from "react";

import { Button } from "@/components/ui/Button";
import { Dialogo } from "@/components/ui/Dialogo";
import { IconoCargando } from "@/components/ui/Iconos";

interface PropsModalConfirmacion {
  abierto: boolean;
  alCerrar: () => void;
  alConfirmar: () => void;
  /** Nombra la acción y el objeto, p. ej. "¿Cancelar el pedido BJ-2026-0042?". */
  titulo: string;
  /** Qué pasa y si se puede deshacer. */
  descripcion?: string;
  /** Verbo y objeto, p. ej. "Cancelar pedido". */
  textoConfirmar: string;
  textoCancelar?: string;
  destructiva?: boolean;
  procesando?: boolean;
  /** Campos extra, como el motivo de una cancelación. */
  children?: ReactNode;
  variante?: "claro" | "marino";
  icono?: ReactNode;
  iconoConfirmar?: ReactNode;
}

export function ModalConfirmacion({
  abierto,
  alCerrar,
  alConfirmar,
  titulo,
  descripcion,
  textoConfirmar,
  textoCancelar = "Volver",
  destructiva = false,
  procesando = false,
  children,
  variante,
  icono,
  iconoConfirmar,
}: PropsModalConfirmacion) {
  return (
    <Dialogo
      abierto={abierto}
      alCerrar={alCerrar}
      titulo={titulo}
      descripcion={descripcion}
      variante={variante}
      icono={icono}
    >
      <form
        onSubmit={(evento) => {
          evento.preventDefault();
          if (!procesando) alConfirmar();
        }}
        className="flex flex-col gap-6"
      >
        {children}
        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <Button variante="outline" onClick={alCerrar} data-autofocus={children ? undefined : true}>
            {textoCancelar}
          </Button>
          <Button
            type="submit"
            variante={destructiva ? "peligro" : "primario"}
            aria-disabled={procesando}
          >
            {procesando ? <IconoCargando tamano={18} /> : iconoConfirmar}
            {textoConfirmar}
          </Button>
        </div>
      </form>
    </Dialogo>
  );
}
