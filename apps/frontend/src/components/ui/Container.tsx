import type { ComponentProps } from "react";

/** Ancho máximo del sitio (1280px) con los márgenes laterales del diseño. */
export function Container({ className = "", ...props }: ComponentProps<"div">) {
  return <div className={`mx-auto w-full max-w-7xl px-4 sm:px-6 ${className}`} {...props} />;
}
