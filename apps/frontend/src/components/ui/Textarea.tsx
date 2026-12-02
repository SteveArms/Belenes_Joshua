import { useId, type ComponentProps } from "react";

import { clasesEtiqueta, ErrorCampo, MarcaObligatorio } from "./Input";

interface PropsTextarea extends ComponentProps<"textarea"> {
  etiqueta: string;
  etiquetaMayusculas?: boolean;
  obligatorio?: boolean;
  error?: string;
  /** Con `longitud`, muestra el contador «120/2000» bajo el campo. */
  maxCaracteres?: number;
  longitud?: number;
  classNameContenedor?: string;
}

export function Textarea({
  etiqueta,
  etiquetaMayusculas = false,
  obligatorio = false,
  error,
  maxCaracteres,
  longitud,
  classNameContenedor = "",
  className = "",
  id,
  ...props
}: PropsTextarea) {
  const idGenerado = useId();
  const idCampo = id ?? idGenerado;
  const idError = `${idCampo}-error`;
  const idContador = `${idCampo}-contador`;
  const conContador = maxCaracteres !== undefined && longitud !== undefined;
  const descritoPor =
    [error && idError, conContador && idContador].filter(Boolean).join(" ") || undefined;

  return (
    <div className={`flex flex-col gap-1.5 ${classNameContenedor}`}>
      <label htmlFor={idCampo} className={clasesEtiqueta({ mayusculas: etiquetaMayusculas })}>
        {etiqueta}
        {obligatorio && <MarcaObligatorio />}
      </label>
      <textarea
        id={idCampo}
        aria-required={obligatorio || undefined}
        aria-invalid={error ? true : undefined}
        aria-describedby={descritoPor}
        className={`w-full rounded-sm border border-tinta-suave bg-blanco px-3.5 py-3 text-base text-tinta placeholder:text-tinta-suave aria-invalid:border-peligro sm:text-sm ${className}`}
        {...props}
      />
      <div className="flex items-start justify-between gap-4 empty:hidden">
        {error && <ErrorCampo id={idError} mensaje={error} />}
        {conContador && (
          <p
            id={idContador}
            className={`ms-auto shrink-0 text-xs tabular-nums ${longitud > maxCaracteres ? "font-semibold text-peligro" : "text-tinta"}`}
          >
            {longitud}/{maxCaracteres}
            <span className="sr-only"> caracteres</span>
          </p>
        )}
      </div>
    </div>
  );
}
