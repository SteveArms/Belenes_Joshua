import type { ComponentProps } from "react";

export type VarianteBadge = "dorado" | "olivo" | "marino";

const variantes: Record<VarianteBadge, string> = {
  dorado: "bg-dorado-suave text-dorado-oscuro",
  olivo: "bg-olivo-suave text-olivo-oscuro",
  marino: "bg-marino text-crema",
};

interface PropsBadge extends ComponentProps<"span"> {
  variante?: VarianteBadge;
}

export function Badge({ variante = "dorado", className = "", ...props }: PropsBadge) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-sm px-2.5 py-1 text-xs font-semibold tracking-wider whitespace-nowrap uppercase ${variantes[variante]} ${className}`}
      {...props}
    />
  );
}
