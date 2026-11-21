"use client";

import Link from "next/link";
import type { ReactNode } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { clasesBoton } from "@/components/ui/Button";
import { IconoCandado } from "@/components/ui/Iconos";
import { tieneCapacidad } from "@/lib/panel/acceso";
import type { Capacidad } from "@/types/panel";

/** Muestra la página solo con la capacidad; si no, "Sin acceso". El backend responde 403 igual. */
export function RequiereCapacidad({ capacidad, children }: { capacidad: Capacidad; children: ReactNode }) {
  const { usuario } = useAuth();
  if (tieneCapacidad(usuario?.capacidades, capacidad)) return children;
  return <SinAcceso />;
}

export function SinAcceso() {
  return (
    <section className="mx-auto flex max-w-lg flex-col items-center rounded-lg border border-transparent bg-blanco px-6 py-14 text-center shadow-tarjeta">
      <span className="inline-flex size-14 items-center justify-center rounded-full bg-crema text-dorado-oscuro">
        <IconoCandado tamano={26} />
      </span>
      <h1 className="mt-5 font-serif text-3xl font-medium text-marino-oscuro">Sin acceso</h1>
      <p className="mt-3 text-pretty text-tinta">
        Tu rol no incluye esta sección. Si la necesitas, pide al administrador que te asigne el rol
        correspondiente.
      </p>
      <Link href="/panel" className={clasesBoton({ className: "mt-8" })}>
        Volver al inicio del panel
      </Link>
    </section>
  );
}
