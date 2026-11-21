"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/auth/AuthProvider";
import { tieneCapacidad } from "@/lib/panel/acceso";

import { esSeccionActiva, SECCIONES_PANEL } from "./navegacion";

/** Enlaces del menú lateral; cada uno aparece solo con su capacidad. */
export function MenuSecciones({ alNavegar }: { alNavegar?: () => void }) {
  const ruta = usePathname();
  const { usuario } = useAuth();
  const secciones = SECCIONES_PANEL.filter(({ capacidad }) =>
    tieneCapacidad(usuario?.capacidades, capacidad),
  );

  return (
    <ul className="flex flex-col gap-1.5">
      {secciones.map(({ href, etiqueta, icono: Icono }) => {
        const activa = esSeccionActiva(ruta, href);
        return (
          <li key={href}>
            <Link
              href={href}
              aria-current={activa ? "page" : undefined}
              onClick={alNavegar}
              className={`flex min-h-12 items-center gap-4 rounded-sm px-5 text-lg transition-colors duration-150 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-blanco ${
                activa
                  ? "bg-dorado-oscuro font-semibold text-blanco"
                  : "text-blanco/85 hover:bg-blanco/10 hover:text-blanco"
              }`}
            >
              <Icono tamano={22} />
              {etiqueta}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
