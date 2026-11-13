import type { ComponentProps } from "react";

export type VarianteBoton = "primario" | "secundario" | "outline" | "outline-inverso" | "peligro";
export type TamanoBoton = "sm" | "md" | "lg";

const base =
  "inline-flex items-center justify-center gap-2 rounded-sm font-semibold tracking-wide uppercase transition-[scale,background-color,border-color,color] duration-150 ease-out motion-safe:not-disabled:not-aria-disabled:active:scale-[0.96] disabled:cursor-not-allowed disabled:opacity-60 aria-disabled:cursor-wait";

const variantes: Record<VarianteBoton, string> = {
  primario: "bg-marino text-blanco hover:bg-marino-oscuro",
  secundario: "bg-dorado-oscuro text-blanco hover:bg-dorado-oscuro/90",
  outline: "border border-marino bg-transparent text-marino-oscuro hover:bg-marino hover:text-blanco",
  /** Sobre fondos marino u olivo oscuros. */
  "outline-inverso": "border border-bruma bg-transparent text-blanco hover:border-blanco hover:bg-blanco/10",
  /** Acciones destructivas, como eliminar. */
  peligro: "bg-peligro text-blanco hover:bg-peligro/90",
};

const tamanos: Record<TamanoBoton, string> = {
  /** Acciones secundarias dentro de tarjetas. */
  sm: "min-h-9 px-3 text-xs",
  md: "min-h-10 px-5 text-sm",
  lg: "min-h-12 px-8 text-sm",
};

/** Clases del botón, para reutilizarlas en enlaces (`<Link className={clasesBoton()}>`). */
export function clasesBoton({
  variante = "primario",
  tamano = "md",
  className = "",
}: { variante?: VarianteBoton; tamano?: TamanoBoton; className?: string } = {}) {
  return `${base} ${variantes[variante]} ${tamanos[tamano]} ${className}`;
}

interface PropsButton extends ComponentProps<"button"> {
  variante?: VarianteBoton;
  tamano?: TamanoBoton;
}

export function Button({ variante, tamano, className, type = "button", ...props }: PropsButton) {
  return <button type={type} className={clasesBoton({ variante, tamano, className })} {...props} />;
}
