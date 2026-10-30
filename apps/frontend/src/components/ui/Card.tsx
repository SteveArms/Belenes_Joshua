import type { ComponentProps, ElementType } from "react";

type PropsCard<T extends ElementType> = {
  /** Elemento HTML a renderizar (por defecto `div`; usa `article` para productos). */
  as?: T;
  /** Aplica el relleno estándar. Desactívalo cuando la tarjeta empieza con una imagen a sangre. */
  relleno?: boolean;
} & Omit<ComponentProps<T>, "as">;

export function Card<T extends ElementType = "div">({
  as,
  relleno = true,
  className = "",
  ...props
}: PropsCard<T>) {
  const Elemento: ElementType = as ?? "div";
  return (
    <Elemento
      className={`overflow-hidden rounded-lg border border-transparent bg-blanco shadow-tarjeta ${relleno ? "p-6" : ""} ${className}`}
      {...props}
    />
  );
}
