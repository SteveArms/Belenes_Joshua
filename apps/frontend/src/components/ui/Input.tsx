import { useId, type ComponentProps, type ReactNode } from "react";

import { IconoAlerta } from "./Iconos";

const variantes = {
  /** Campo blanco estándar. */
  blanco: "min-h-10 bg-blanco",
  /** Campo relleno y más alto, como en los formularios de acceso. */
  relleno: "min-h-12 bg-crema",
};

interface PropsInput extends ComponentProps<"input"> {
  variante?: keyof typeof variantes;
  /** Texto de la etiqueta. Siempre obligatorio, aunque se oculte visualmente. */
  etiqueta: string;
  /** Oculta la etiqueta visualmente (sigue disponible para lectores de pantalla). */
  etiquetaOculta?: boolean;
  /** Clases del contenedor (etiqueta + campo). */
  classNameContenedor?: string;
  /** Mensaje de error del campo; marca el input como inválido y se anuncia con él. */
  error?: string;
  /** Requisito del campo, visible antes de escribir. */
  ayuda?: string;
  /** Icono decorativo al inicio del campo. */
  icono?: ReactNode;
  /** Control al final del campo, p. ej. el botón para mostrar la contraseña. */
  accesorio?: ReactNode;
  /** Enlace o acción alineada a la derecha de la etiqueta. */
  accionEtiqueta?: ReactNode;
  /** Etiqueta pequeña en mayúsculas, como en los formularios del panel. */
  etiquetaMayusculas?: boolean;
  /** Añade el asterisco visible de campo obligatorio. */
  obligatorio?: boolean;
}

export function Input({
  etiqueta,
  etiquetaOculta = false,
  classNameContenedor = "",
  className = "",
  error,
  ayuda,
  icono,
  accesorio,
  accionEtiqueta,
  variante = "blanco",
  etiquetaMayusculas = false,
  obligatorio = false,
  id,
  ...props
}: PropsInput) {
  const idGenerado = useId();
  const idCampo = id ?? idGenerado;
  const idAyuda = `${idCampo}-ayuda`;
  const idError = `${idCampo}-error`;
  const descritoPor = [ayuda && idAyuda, error && idError].filter(Boolean).join(" ") || undefined;

  return (
    <div className={`flex flex-col gap-1.5 ${classNameContenedor}`}>
      <div className="flex items-baseline justify-between gap-4">
        <label
          htmlFor={idCampo}
          className={clasesEtiqueta({ oculta: etiquetaOculta, mayusculas: etiquetaMayusculas })}
        >
          {etiqueta}
          {obligatorio && <MarcaObligatorio />}
        </label>
        {accionEtiqueta}
      </div>
      <div className="relative">
        {icono && (
          <span className="pointer-events-none absolute inset-y-0 start-3.5 flex items-center text-tinta-suave">
            {icono}
          </span>
        )}
        <input
          id={idCampo}
          aria-required={obligatorio || undefined}
          aria-invalid={error ? true : undefined}
          aria-describedby={descritoPor}
          className={`w-full rounded-sm border border-tinta-suave px-3.5 text-base text-tinta placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 aria-invalid:border-peligro sm:text-sm ${variantes[variante]} ${icono ? "ps-11" : ""} ${accesorio ? "pe-12" : ""} ${className}`}
          {...props}
        />
        {accesorio && (
          <span className="absolute inset-y-0 end-1 flex items-center">{accesorio}</span>
        )}
      </div>
      {ayuda && (
        <p id={idAyuda} className="text-sm text-pretty text-tinta">
          {ayuda}
        </p>
      )}
      {error && <ErrorCampo id={idError} mensaje={error} />}
    </div>
  );
}

/** Clases de la etiqueta de un campo; las comparten Input, Select y Textarea. */
export function clasesEtiqueta({ oculta = false, mayusculas = false } = {}) {
  if (oculta) return "sr-only";
  return mayusculas
    ? "text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase"
    : "text-sm font-medium text-marino-oscuro";
}

export function ErrorCampo({ id, mensaje }: { id: string; mensaje: string }) {
  return (
    <p id={id} className="flex gap-1.5 text-sm text-pretty text-peligro">
      <IconoAlerta tamano={16} className="mt-0.5 shrink-0" />
      {mensaje}
    </p>
  );
}

export function MarcaObligatorio() {
  return (
    <span aria-hidden className="ms-0.5 text-peligro">
      *
    </span>
  );
}
