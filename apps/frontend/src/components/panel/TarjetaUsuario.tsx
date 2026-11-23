"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { IconoCargando, IconoSalir } from "@/components/ui/Iconos";
import { nombreRol } from "@/lib/panel/acceso";

function iniciales(nombre: string) {
  const partes = nombre.split(/[\s@.]+/).filter(Boolean);
  return ((partes[0]?.[0] ?? "") + (partes[1]?.[0] ?? "")).toUpperCase() || "?";
}

/** Quién está conectado, con su rol y el botón para cerrar sesión. Va sobre fondo marino. */
export function TarjetaUsuario() {
  const { usuario, logout } = useAuth();
  const router = useRouter();
  const [saliendo, setSaliendo] = useState(false);

  if (!usuario) return null;
  const nombre = [usuario.first_name, usuario.last_name].filter(Boolean).join(" ") || usuario.email;

  async function cerrarSesion() {
    if (saliendo) return;
    setSaliendo(true);
    try {
      await logout();
    } finally {
      router.replace("/");
    }
  }

  return (
    <div className="flex items-center gap-3 rounded-md bg-blanco/8 p-3">
      <span
        aria-hidden
        className="inline-flex size-10 shrink-0 items-center justify-center rounded-md bg-dorado-suave text-sm font-semibold text-dorado-oscuro"
      >
        {iniciales(nombre)}
      </span>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-semibold text-crema" title={nombre}>
          {nombre}
        </p>
        <p className="truncate text-xs text-bruma">{nombreRol(usuario.roles)}</p>
      </div>
      <button
        type="button"
        onClick={cerrarSesion}
        aria-disabled={saliendo}
        aria-label="Cerrar sesión"
        title="Cerrar sesión"
        className="inline-flex size-10 shrink-0 items-center justify-center rounded-md text-bruma transition-colors duration-150 hover:bg-blanco/10 hover:text-crema focus-visible:outline-2 focus-visible:outline-blanco aria-disabled:cursor-wait"
      >
        {saliendo ? <IconoCargando tamano={20} /> : <IconoSalir tamano={20} className="rtl:-scale-x-100" />}
      </button>
    </div>
  );
}
