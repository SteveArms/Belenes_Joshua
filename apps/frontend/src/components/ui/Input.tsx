import { useId, type ComponentProps } from "react";

interface PropsInput extends ComponentProps<"input"> {
  /** Texto de la etiqueta. Siempre obligatorio, aunque se oculte visualmente. */
  etiqueta: string;
  /** Oculta la etiqueta visualmente (sigue disponible para lectores de pantalla). */
  etiquetaOculta?: boolean;
  /** Clases del contenedor (etiqueta + campo). */
  classNameContenedor?: string;
}

export function Input({
  etiqueta,
  etiquetaOculta = false,
  classNameContenedor = "",
  className = "",
  id,
  ...props
}: PropsInput) {
  const idGenerado = useId();
  const idCampo = id ?? idGenerado;
  return (
    <div className={`flex flex-col gap-1.5 ${classNameContenedor}`}>
      <label
        htmlFor={idCampo}
        className={etiquetaOculta ? "sr-only" : "text-sm font-medium text-marino-oscuro"}
      >
        {etiqueta}
      </label>
      <input
        id={idCampo}
        className={`min-h-10 w-full rounded-sm border border-tinta-suave bg-blanco px-3.5 text-base text-tinta placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 sm:text-sm ${className}`}
        {...props}
      />
    </div>
  );
}
