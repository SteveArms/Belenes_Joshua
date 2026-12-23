import type { ReactNode } from "react";

interface PropsEncabezado {
  id: string;
  icono: ReactNode;
  antetitulo: string;
  titulo: string;
}

export function Encabezado({ id, icono, antetitulo, titulo }: PropsEncabezado) {
  return (
    <div className="flex items-center gap-4">
      <span className="flex size-11 shrink-0 items-center justify-center rounded-sm bg-dorado-suave/60 text-dorado-oscuro">
        {icono}
      </span>
      <div>
        <p className="text-xs font-semibold tracking-[0.16em] text-dorado-oscuro uppercase">{antetitulo}</p>
        <h2 id={id} className="mt-0.5 font-serif text-xl leading-snug font-bold text-marino-oscuro">{titulo}</h2>
      </div>
    </div>
  );
}
