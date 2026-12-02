import { ChevronDown } from "lucide-react";
import { useId, type ComponentProps, type ReactNode } from "react";

import { clasesEtiqueta, ErrorCampo, MarcaObligatorio } from "./Input";

interface PropsSelect extends ComponentProps<"select"> {
  etiqueta: string;
  etiquetaMayusculas?: boolean;
  obligatorio?: boolean;
  error?: string;
  /** Icono decorativo al inicio del campo. */
  icono?: ReactNode;
  classNameContenedor?: string;
}

export function Select({
  etiqueta,
  etiquetaMayusculas = false,
  obligatorio = false,
  error,
  icono,
  classNameContenedor = "",
  className = "",
  id,
  children,
  ...props
}: PropsSelect) {
  const idGenerado = useId();
  const idCampo = id ?? idGenerado;
  const idError = `${idCampo}-error`;

  return (
    <div className={`flex flex-col gap-1.5 ${classNameContenedor}`}>
      <label htmlFor={idCampo} className={clasesEtiqueta({ mayusculas: etiquetaMayusculas })}>
        {etiqueta}
        {obligatorio && <MarcaObligatorio />}
      </label>
      <div className="relative">
        {icono && (
          <span className="pointer-events-none absolute inset-y-0 start-3.5 flex items-center text-tinta-suave">
            {icono}
          </span>
        )}
        <select
          id={idCampo}
          aria-required={obligatorio || undefined}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? idError : undefined}
          className={`min-h-10 w-full cursor-pointer appearance-none rounded-sm border border-tinta-suave bg-blanco ps-3.5 pe-10 text-base text-tinta aria-invalid:border-peligro sm:text-sm ${icono ? "ps-11" : ""} ${className}`}
          {...props}
        >
          {children}
        </select>
        <ChevronDown
          aria-hidden
          size={16}
          strokeWidth={1.75}
          className="pointer-events-none absolute inset-y-0 end-3.5 my-auto text-tinta-suave"
        />
      </div>
      {error && <ErrorCampo id={idError} mensaje={error} />}
    </div>
  );
}
