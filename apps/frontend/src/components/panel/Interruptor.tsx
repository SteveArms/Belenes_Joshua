"use client";

import type { ComponentProps } from "react";

interface PropsInterruptor extends Omit<ComponentProps<"button">, "onChange" | "role"> {
  activo: boolean;
  alCambiar: (activo: boolean) => void;
  /** Color encendido: marino (por defecto) o dorado, como "Destacado". */
  tono?: "marino" | "dorado";
}

/** Interruptor de encendido y apagado (role="switch"). Necesita aria-label o aria-labelledby. */
export function Interruptor({ activo, alCambiar, tono = "marino", className = "", ...props }: PropsInterruptor) {
  const encendido = tono === "dorado" ? "bg-dorado-oscuro" : "bg-marino-oscuro";
  return (
    <button
      type="button"
      role="switch"
      aria-checked={activo}
      onClick={() => alCambiar(!activo)}
      className={`relative inline-flex h-7 w-13 shrink-0 items-center rounded-full border border-transparent transition-colors duration-150 disabled:cursor-not-allowed disabled:opacity-50 ${
        activo ? encendido : "bg-bruma"
      } ${className}`}
      {...props}
    >
      <span
        aria-hidden
        className={`absolute top-0.5 start-0.5 size-[1.375rem] rounded-full bg-blanco shadow-tarjeta motion-safe:transition-transform motion-safe:duration-150 ${
          activo ? "translate-x-6 rtl:-translate-x-6" : ""
        }`}
      />
    </button>
  );
}
