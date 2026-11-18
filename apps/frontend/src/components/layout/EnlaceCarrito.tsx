"use client";

import Link from "next/link";

import { useCarrito } from "@/components/carrito/CarritoProvider";
import { IconoBolsa } from "@/components/ui/Iconos";

const reglasPlural = new Intl.PluralRules("es");

function etiquetaCarrito(cantidad: number) {
  if (cantidad === 0) return "Carrito";
  return reglasPlural.select(cantidad) === "one"
    ? `Carrito, ${cantidad} producto`
    : `Carrito, ${cantidad} productos`;
}

export function EnlaceCarrito({ className }: { className: string }) {
  const { totalUnidades } = useCarrito();
  return (
    <Link href="/carrito" aria-label={etiquetaCarrito(totalUnidades)} className={className}>
      <IconoBolsa tamano={22} />
      {totalUnidades > 0 && (
        <span
          aria-hidden
          className="absolute end-0.5 top-0.5 inline-flex min-w-4.5 items-center justify-center rounded-full bg-dorado-oscuro px-1 text-[0.625rem] leading-4.5 font-bold text-blanco tabular-nums"
        >
          {totalUnidades > 99 ? "99+" : totalUnidades}
        </span>
      )}
    </Link>
  );
}
