"use client";

import { Minus, Plus } from "lucide-react";
import { useId, useState } from "react";

import { Button } from "@/components/ui/Button";
import { IconoBolsa } from "@/components/ui/Iconos";

const MINIMO = 1;
const MAXIMO = 99;

const claseBotonCantidad =
  "inline-flex size-12 items-center justify-center text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40";

export function CompraProducto({ nombre }: { nombre: string }) {
  const [cantidad, setCantidad] = useState(MINIMO);
  const id = useId();

  function cambiar(valor: number) {
    setCantidad(Math.min(MAXIMO, Math.max(MINIMO, Number.isFinite(valor) ? valor : MINIMO)));
  }

  return (
    <div className="flex flex-col gap-3 sm:flex-row">
      <div className="flex items-center rounded-sm border border-tinta-suave bg-blanco">
        <label htmlFor={id} className="sr-only">
          Cantidad
        </label>
        <button
          type="button"
          aria-label="Quitar una unidad"
          onClick={() => cambiar(cantidad - 1)}
          disabled={cantidad <= MINIMO}
          className={claseBotonCantidad}
        >
          <Minus aria-hidden size={16} />
        </button>
        <input
          id={id}
          type="number"
          inputMode="numeric"
          min={MINIMO}
          max={MAXIMO}
          value={cantidad}
          onChange={(evento) => cambiar(Number.parseInt(evento.target.value, 10))}
          className="h-12 w-12 flex-1 bg-transparent text-center font-semibold text-marino-oscuro tabular-nums [appearance:textfield] sm:flex-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
        />
        <button
          type="button"
          aria-label="Añadir una unidad"
          onClick={() => cambiar(cantidad + 1)}
          disabled={cantidad >= MAXIMO}
          className={claseBotonCantidad}
        >
          <Plus aria-hidden size={16} />
        </button>
      </div>

      {/* TODO(Día 5): enviar al carrito el id de la variante elegida (?tamano=) y la `cantidad`, nunca solo el id del producto. */}
      <Button variante="secundario" tamano="lg" className="flex-1">
        <IconoBolsa tamano={18} />
        Agregar al carrito
        <span className="sr-only">: {nombre}</span>
      </Button>
    </div>
  );
}
