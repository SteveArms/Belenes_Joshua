import { useId, type ComponentProps, type ReactNode } from "react";

import { IconoChevronAbajo } from "@/components/ui/Iconos";

interface PropsSelectFiltro extends ComponentProps<"select"> {
  etiqueta: string;
  icono?: ReactNode;
}

/** Select de filtro con su etiqueta en la misma caja: "CATEGORÍA: Todas". */
export function SelectFiltro({ etiqueta, icono, className = "", children, ...props }: PropsSelectFiltro) {
  const id = useId();
  return (
    <div className={`relative flex min-h-12 items-center gap-2 rounded-md bg-crema ps-4 pe-10 ${className}`}>
      {icono && <span className="text-dorado-oscuro">{icono}</span>}
      <label htmlFor={id} className="text-xs font-semibold tracking-[0.12em] whitespace-nowrap text-marino-oscuro uppercase">
        {etiqueta}:
      </label>
      <select
        id={id}
        className="min-w-0 flex-1 appearance-none bg-transparent py-2 text-base text-tinta outline-offset-4 sm:text-sm"
        {...props}
      >
        {children}
      </select>
      <IconoChevronAbajo
        tamano={18}
        className="pointer-events-none absolute end-3 top-1/2 -translate-y-1/2 text-marino-oscuro"
      />
    </div>
  );
}
