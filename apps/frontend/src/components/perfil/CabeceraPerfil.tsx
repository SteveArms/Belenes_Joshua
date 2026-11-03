"use client";

import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { IconoCorreo, IconoSalir, IconoTelefono } from "@/components/ui/Iconos";
import type { Usuario } from "@/types/usuario";

const formatoMes = new Intl.DateTimeFormat("es", { month: "long", year: "numeric" });

function iniciales({ first_name, last_name, email }: Usuario) {
  const letras = `${first_name.trim()[0] ?? ""}${last_name.trim()[0] ?? ""}`;
  return (letras || email[0]).toUpperCase();
}

export function nombreCompleto(usuario: Usuario) {
  return `${usuario.first_name} ${usuario.last_name}`.trim() || usuario.email;
}

interface PropsCabeceraPerfil {
  usuario: Usuario;
  cerrandoSesion: boolean;
  alCerrarSesion: () => void;
}

export function CabeceraPerfil({ usuario, cerrandoSesion, alCerrarSesion }: PropsCabeceraPerfil) {
  return (
    <Card className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex min-w-0 items-center gap-5">
        <span
          aria-hidden
          className="inline-flex size-20 shrink-0 items-center justify-center rounded-lg bg-marino-oscuro font-serif text-2xl font-bold text-dorado-suave"
        >
          {iniciales(usuario)}
        </span>
        <div className="min-w-0">
          <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
            Cliente desde {formatoMes.format(new Date(usuario.fecha_creacion))}
          </p>
          <h1 className="mt-1 font-serif text-3xl leading-tight font-bold text-balance break-words text-marino-oscuro">
            {nombreCompleto(usuario)}
          </h1>
          <ul className="mt-2 flex flex-col gap-x-5 gap-y-1 text-sm text-tinta sm:flex-row sm:flex-wrap">
            <li className="flex min-w-0 items-center gap-2">
              <IconoCorreo tamano={16} className="shrink-0" />
              <span className="truncate">{usuario.email}</span>
            </li>
            {usuario.telefono && (
              <li className="flex items-center gap-2">
                <IconoTelefono tamano={16} className="shrink-0" />
                {usuario.telefono}
              </li>
            )}
          </ul>
        </div>
      </div>
      <Button
        variante="outline"
        aria-disabled={cerrandoSesion || undefined}
        onClick={() => !cerrandoSesion && alCerrarSesion()}
        className="shrink-0"
      >
        <IconoSalir tamano={18} />
        Cerrar sesión
      </Button>
    </Card>
  );
}
