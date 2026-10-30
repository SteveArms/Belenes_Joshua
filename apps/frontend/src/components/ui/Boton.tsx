import type { ComponentProps } from "react";

type Variante = "principal" | "secundario";

const estilosVariante: Record<Variante, string> = {
  principal: "bg-acento text-sobre-acento hover:bg-acento-hover",
  secundario: "border border-borde-control bg-superficie text-texto hover:bg-fondo",
};

interface PropsBoton extends ComponentProps<"button"> {
  variante?: Variante;
}

/** Botón base. Al pulsar escala a 0.96 (solo si el usuario no pide movimiento reducido). */
export function Boton({ variante = "principal", className = "", type = "button", ...props }: PropsBoton) {
  return (
    <button
      type={type}
      className={`inline-flex min-h-10 items-center justify-center gap-2 rounded-lg px-4 text-sm font-medium transition-[scale,background-color] duration-150 ease-out motion-safe:enabled:active:scale-[0.96] disabled:cursor-not-allowed disabled:opacity-60 ${estilosVariante[variante]} ${className}`}
      {...props}
    />
  );
}
