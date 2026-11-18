"use client";

import { Minus, Plus } from "lucide-react";
import { useId, useState } from "react";

const MINIMO = 1;

const claseBoton =
  "inline-flex size-10 items-center justify-center text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40";

interface PropsSelectorCantidad {
  valor: number;
  maximo: number;
  /** Nombre del producto y tamaño, para las etiquetas de lectores de pantalla. */
  nombre: string;
  deshabilitado?: boolean;
  alCambiar: (cantidad: number) => void;
}

/** El campo solo confirma al salir o con Enter, para no enviar una petición por tecla. */
export function SelectorCantidad({
  valor,
  maximo,
  nombre,
  deshabilitado = false,
  alCambiar,
}: PropsSelectorCantidad) {
  const id = useId();
  const [borrador, setBorrador] = useState<string | null>(null);
  const tope = Math.max(MINIMO, maximo);

  function confirmar(cantidad: number) {
    setBorrador(null);
    if (!Number.isFinite(cantidad)) return;
    const ajustada = Math.min(tope, Math.max(MINIMO, cantidad));
    if (ajustada !== valor) alCambiar(ajustada);
  }

  return (
    <div className="inline-flex items-center rounded-sm border border-tinta-suave bg-blanco">
      <label htmlFor={id} className="sr-only">
        Cantidad de {nombre}
      </label>
      <button
        type="button"
        aria-label={`Quitar una unidad de ${nombre}`}
        onClick={() => confirmar(Math.min(valor - 1, tope))}
        disabled={deshabilitado || valor <= MINIMO}
        className={claseBoton}
      >
        <Minus aria-hidden size={16} />
      </button>
      <input
        id={id}
        type="number"
        inputMode="numeric"
        min={MINIMO}
        max={tope}
        value={borrador ?? valor}
        disabled={deshabilitado}
        onChange={(evento) => setBorrador(evento.target.value)}
        onBlur={(evento) => confirmar(Number.parseInt(evento.target.value, 10))}
        onKeyDown={(evento) => {
          if (evento.key === "Enter") confirmar(Number.parseInt(evento.currentTarget.value, 10));
        }}
        className="h-10 w-11 bg-transparent text-center text-base font-semibold text-marino-oscuro tabular-nums [appearance:textfield] disabled:opacity-40 [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
      />
      <button
        type="button"
        aria-label={`Añadir una unidad de ${nombre}`}
        onClick={() => confirmar(valor + 1)}
        disabled={deshabilitado || valor >= tope}
        className={claseBoton}
      >
        <Plus aria-hidden size={16} />
      </button>
    </div>
  );
}
