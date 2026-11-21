"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { IconoSalir, IconoTienda, IconoUsuario } from "@/components/ui/Iconos";
import { nombreRol } from "@/lib/panel/acceso";

const claseAccion =
  "inline-flex min-h-10 items-center gap-2 rounded-sm text-base font-medium tracking-wide transition-colors duration-150";

export function BarraSuperior() {
  const { usuario, logout } = useAuth();
  const router = useRouter();
  const [saliendo, setSaliendo] = useState(false);

  if (!usuario) return null;
  const nombre = [usuario.first_name, usuario.last_name].filter(Boolean).join(" ") || usuario.email;

  async function cerrarSesion() {
    setSaliendo(true);
    try {
      await logout();
    } finally {
      router.replace("/");
    }
  }

  return (
    <header className="border-b border-linea/60 bg-blanco/60">
      <div className="flex min-h-16 items-center justify-end gap-x-6 gap-y-2 px-4 sm:px-6 lg:min-h-20 lg:px-9">
        <Link
          href="/"
          className={`${claseAccion} text-dorado-oscuro hover:text-marino-oscuro`}
        >
          <IconoTienda tamano={20} />
          <span className="max-sm:sr-only">Ver tienda</span>
        </Link>

        <p className="min-w-0 truncate text-base text-tinta max-md:hidden">
          {nombre} · {nombreRol(usuario.roles)}
        </p>

        <button
          type="button"
          onClick={cerrarSesion}
          aria-disabled={saliendo}
          className={`${claseAccion} text-marino-oscuro hover:text-dorado-oscuro`}
        >
          <IconoSalir tamano={20} />
          <span className="max-sm:sr-only">Cerrar sesión</span>
        </button>

        <span className="inline-flex size-10 shrink-0 items-center justify-center rounded-lg bg-marino-oscuro text-blanco">
          <IconoUsuario tamano={20} />
          <span className="sr-only md:hidden">
            {nombre} · {nombreRol(usuario.roles)}
          </span>
        </span>
      </div>
    </header>
  );
}
