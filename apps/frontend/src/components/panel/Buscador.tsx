"use client";

import { useEffect, useEffectEvent, useId, useRef, useState } from "react";

import { IconoBuscar } from "@/components/ui/Iconos";

const ESPERA_MS = 300;

interface PropsBuscador {
  /** Nombre del campo para lectores de pantalla, p. ej. "Buscar pedidos". */
  etiqueta: string;
  placeholder?: string;
  valorInicial?: string;
  /** Se llama al dejar de escribir o al pulsar Enter. */
  alBuscar: (texto: string) => void;
  className?: string;
  /** "flotante": caja blanca con sombra; "relleno": fondo crema dentro de una tarjeta. */
  variante?: "flotante" | "relleno";
}

export function Buscador({
  etiqueta,
  placeholder,
  valorInicial = "",
  alBuscar,
  className = "",
  variante = "flotante",
}: PropsBuscador) {
  const id = useId();
  const [texto, setTexto] = useState(valorInicial);
  const ultimo = useRef(valorInicial.trim());

  function buscar(valor: string) {
    const limpio = valor.trim();
    if (limpio === ultimo.current) return;
    ultimo.current = limpio;
    alBuscar(limpio);
  }

  const buscarTrasEspera = useEffectEvent(buscar);

  useEffect(() => {
    const espera = setTimeout(() => buscarTrasEspera(texto), ESPERA_MS);
    return () => clearTimeout(espera);
  }, [texto]);

  return (
    <form
      role="search"
      onSubmit={(evento) => {
        evento.preventDefault();
        buscar(texto);
      }}
      className={`relative ${className}`}
    >
      <label htmlFor={id} className="sr-only">
        {etiqueta}
      </label>
      <span className="pointer-events-none absolute inset-y-0 start-4 flex items-center text-dorado-oscuro">
        <IconoBuscar tamano={20} />
      </span>
      <input
        id={id}
        type="search"
        value={texto}
        onChange={(evento) => setTexto(evento.target.value)}
        placeholder={placeholder}
        autoComplete="off"
        spellCheck={false}
        className={`min-h-12 w-full rounded-md border border-transparent ps-12 pe-4 text-base text-tinta placeholder:text-tinta-suave ${
          variante === "relleno" ? "bg-crema" : "bg-blanco shadow-tarjeta"
        }`}
      />
    </form>
  );
}
