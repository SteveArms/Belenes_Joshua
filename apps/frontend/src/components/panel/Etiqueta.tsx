import type { ReactNode } from "react";

/** Etiqueta pequeña dorada en mayúsculas con "✦", sobre los títulos del panel. */
export function Etiqueta({ children, destello = true }: { children: ReactNode; destello?: boolean }) {
  return (
    <p className="flex items-center gap-2 text-xs font-semibold tracking-[0.15em] text-dorado-oscuro uppercase">
      {destello && <span aria-hidden>✦</span>}
      {children}
    </p>
  );
}
