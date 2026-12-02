"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/auth/AuthProvider";
import { tieneCapacidad } from "@/lib/panel/acceso";
import { useMensajesNuevos } from "@/lib/panel/mensajesNuevos";

import { esSeccionActiva, SECCIONES_PANEL } from "./navegacion";

/** Enlaces del menú lateral; cada uno aparece solo con su capacidad. */
export function MenuSecciones({ alNavegar }: { alNavegar?: () => void }) {
  const ruta = usePathname();
  const { usuario } = useAuth();
  const secciones = SECCIONES_PANEL.filter(({ capacidad }) =>
    tieneCapacidad(usuario?.capacidades, capacidad),
  );
  const nuevos = useMensajesNuevos(tieneCapacidad(usuario?.capacidades, "contacto.gestionar"));

  return (
    <ul className="flex flex-col gap-1">
      {secciones.map(({ href, etiqueta, icono: Icono, conContador }) => {
        const activa = esSeccionActiva(ruta, href);
        return (
          <li key={href}>
            <Link
              href={href}
              aria-current={activa ? "page" : undefined}
              onClick={alNavegar}
              className={`flex min-h-11 items-center gap-3 rounded-md px-3 text-base transition-colors duration-150 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-blanco ${
                activa
                  ? "bg-dorado-oscuro font-semibold text-blanco"
                  : "text-bruma hover:bg-blanco/10 hover:text-crema"
              }`}
            >
              <Icono tamano={20} />
              {etiqueta}
              {conContador && nuevos ? (
                <span className="ms-auto min-w-6 rounded-full bg-dorado-suave px-2 py-0.5 text-center text-xs font-semibold text-marino-oscuro tabular-nums">
                  {nuevos > 99 ? "99+" : nuevos}
                  <span className="sr-only">{nuevos === 1 ? " nuevo" : " nuevos"}</span>
                </span>
              ) : null}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
