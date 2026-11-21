"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { IconoCargando } from "@/components/ui/Iconos";

import { BarraLateral } from "./BarraLateral";
import { BarraSuperior } from "./BarraSuperior";

/**
 * Estructura del panel. Si no hay sesión manda al login, y si el usuario no es
 * personal, a la tienda. Solo es comodidad: los permisos los revisa el backend.
 */
export function PlantillaPanel({ children }: { children: ReactNode }) {
  const { usuario, cargando } = useAuth();
  const router = useRouter();
  const ruta = usePathname();

  useEffect(() => {
    if (cargando) return;
    if (!usuario) router.replace(`/login?siguiente=${encodeURIComponent(ruta)}`);
    else if (!usuario.es_personal) router.replace("/");
  }, [cargando, usuario, router, ruta]);

  if (!usuario?.es_personal) return <CargandoPanel />;

  return (
    <div className="flex min-h-dvh flex-1 flex-col lg:flex-row">
      <BarraLateral />
      <div className="flex min-w-0 flex-1 flex-col">
        <BarraSuperior />
        <main id="contenido" tabIndex={-1} className="flex-1 px-4 py-8 sm:px-6 lg:px-9 lg:py-11">
          {children}
        </main>
      </div>
    </div>
  );
}

export function CargandoPanel() {
  return (
    <div role="status" className="flex min-h-dvh flex-1 items-center justify-center gap-3 text-tinta">
      <IconoCargando tamano={22} />
      Cargando el panel…
    </div>
  );
}
