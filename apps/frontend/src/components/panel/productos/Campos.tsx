import { useId, type ComponentProps, type ReactNode } from "react";

import { IconoAlerta, IconoChevronAbajo } from "@/components/ui/Iconos";

const claseEtiqueta = "text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase";
const claseCampo =
  "w-full rounded-sm border border-tinta-suave bg-crema px-3.5 text-base text-tinta placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 aria-invalid:border-peligro sm:text-sm";

interface PropsCampo {
  etiqueta: string;
  error?: string;
  ayuda?: ReactNode;
  accion?: ReactNode;
  className?: string;
}

function Envoltura({
  id,
  etiqueta,
  error,
  ayuda,
  accion,
  className = "",
  children,
}: PropsCampo & { id: string; children: ReactNode }) {
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <div className="flex items-baseline justify-between gap-4">
        <label htmlFor={id} className={claseEtiqueta}>
          {etiqueta}
        </label>
        {accion}
      </div>
      {children}
      {ayuda && !error && (
        <p id={`${id}-ayuda`} className="text-sm text-pretty text-tinta">
          {ayuda}
        </p>
      )}
      {error && (
        <p id={`${id}-error`} className="flex gap-1.5 text-sm text-pretty text-peligro">
          <IconoAlerta tamano={16} className="mt-0.5 shrink-0" />
          {error}
        </p>
      )}
    </div>
  );
}

function descritoPor(id: string, { error, ayuda }: PropsCampo) {
  if (error) return `${id}-error`;
  return ayuda ? `${id}-ayuda` : undefined;
}

export function CampoArea({
  etiqueta,
  error,
  ayuda,
  accion,
  className,
  ...props
}: PropsCampo & Omit<ComponentProps<"textarea">, "className">) {
  const id = useId();
  return (
    <Envoltura id={id} etiqueta={etiqueta} error={error} ayuda={ayuda} accion={accion} className={className}>
      <textarea
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={descritoPor(id, { etiqueta, error, ayuda })}
        className={`${claseCampo} min-h-28 py-3 leading-relaxed`}
        {...props}
      />
    </Envoltura>
  );
}

export function CampoSelect({
  etiqueta,
  error,
  ayuda,
  accion,
  className,
  children,
  ...props
}: PropsCampo & Omit<ComponentProps<"select">, "className">) {
  const id = useId();
  return (
    <Envoltura id={id} etiqueta={etiqueta} error={error} ayuda={ayuda} accion={accion} className={className}>
      <div className="relative">
        <select
          id={id}
          aria-invalid={error ? true : undefined}
          aria-describedby={descritoPor(id, { etiqueta, error, ayuda })}
          className={`${claseCampo} min-h-12 appearance-none pe-10`}
          {...props}
        >
          {children}
        </select>
        <IconoChevronAbajo
          tamano={18}
          className="pointer-events-none absolute end-3.5 top-1/2 -translate-y-1/2 text-marino-oscuro"
        />
      </div>
    </Envoltura>
  );
}

interface PropsSeccion {
  numero: string;
  titulo: string;
  nota?: ReactNode;
  accion?: ReactNode;
  children: ReactNode;
}

/** Tarjeta numerada del formulario: "01 Datos generales". */
export function SeccionFormulario({ numero, titulo, nota, accion, children }: PropsSeccion) {
  const id = useId();
  return (
    <section
      aria-labelledby={id}
      className="rounded-lg border border-transparent bg-blanco p-6 shadow-tarjeta sm:p-10"
    >
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h2 id={id} className="flex items-center gap-3 font-serif text-2xl font-medium text-marino-oscuro">
          <span className="rounded-sm bg-dorado-suave/60 px-2 py-0.5 font-sans text-xs font-semibold text-dorado-oscuro tabular-nums">
            {numero}
          </span>
          {titulo}
        </h2>
        {accion ?? (nota && <p className="text-sm text-tinta">{nota}</p>)}
      </div>
      <div className="mt-8">{children}</div>
    </section>
  );
}
