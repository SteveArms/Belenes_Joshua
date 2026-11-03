import type { ReactNode } from "react";

import { IconoDestello } from "@/components/ui/Iconos";

interface PropsEncabezadoSeccion {
  id: string;
  antetitulo: string;
  titulo: string;
  descripcion?: string;
  accion?: ReactNode;
}

export function EncabezadoSeccion({ id, antetitulo, titulo, descripcion, accion }: PropsEncabezadoSeccion) {
  return (
    <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <p className="flex items-center gap-2 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
          <IconoDestello tamano={10} />
          {antetitulo}
        </p>
        <h2
          id={id}
          className="mt-1 font-serif text-2xl leading-tight font-bold tracking-[-0.01em] text-balance text-marino-oscuro"
        >
          {titulo}
        </h2>
        {descripcion && <p className="mt-1 text-sm text-pretty text-tinta">{descripcion}</p>}
      </div>
      {accion}
    </div>
  );
}
