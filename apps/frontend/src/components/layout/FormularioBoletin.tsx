"use client";

import type { FormEvent } from "react";

import { Button } from "@/components/ui/Button";
import { IconoEnviar } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";

/** Suscripción al boletín. Pendiente: aún no existe el endpoint en el backend. */
export function FormularioBoletin() {
  function alEnviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    // TODO: conectar con el endpoint de suscripción cuando exista en la API.
  }

  return (
    <form onSubmit={alEnviar} className="flex flex-col gap-3 sm:flex-row">
      <Input
        etiqueta="Correo electrónico"
        etiquetaOculta
        type="email"
        name="correo"
        autoComplete="email"
        required
        placeholder="Tu correo electrónico"
        classNameContenedor="flex-1"
        className="border-transparent"
      />
      <Button type="submit" variante="secundario">
        Unirse
        <IconoEnviar tamano={18} />
      </Button>
    </form>
  );
}
