"use client";

import { Minus, Plus } from "lucide-react";
import { useId, useState } from "react";

import { Button } from "@/components/ui/Button";
import { IconoBolsa } from "@/components/ui/Iconos";
import { useVarianteElegida } from "@/lib/catalogo/useVarianteElegida";
import type { MapaDisponibilidad } from "@/lib/catalogo/variantes";
import type { Variante } from "@/types/catalogo";
import type { DisponibilidadVariante } from "@/types/inventario";

const MINIMO = 1;
// Sin datos de inventario no se limita: el backend valida al comprar.
const MAXIMO_SIN_DATOS = 99;
const plural = new Intl.PluralRules("es-PE");

const claseBotonCantidad =
  "inline-flex size-12 items-center justify-center text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40";

interface PropsControles {
  nombre: string;
  disponibilidad: DisponibilidadVariante | null;
}

export function ControlesCompra({ nombre, disponibilidad }: PropsControles) {
  const agotado = disponibilidad?.estado === "agotado";
  const maximo = Math.max(MINIMO, disponibilidad?.cantidad_maxima ?? MAXIMO_SIN_DATOS);
  const [cantidad, setCantidad] = useState(MINIMO);
  const id = useId();
  const enElLimite = Boolean(disponibilidad) && !agotado && cantidad >= maximo;

  function cambiar(valor: number) {
    setCantidad(Math.min(maximo, Math.max(MINIMO, Number.isFinite(valor) ? valor : MINIMO)));
  }

  return (
    <div>
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="flex items-center rounded-sm border border-tinta-suave bg-blanco">
          <label htmlFor={id} className="sr-only">
            Cantidad
          </label>
          <button
            type="button"
            aria-label="Quitar una unidad"
            onClick={() => cambiar(cantidad - 1)}
            disabled={agotado || cantidad <= MINIMO}
            className={claseBotonCantidad}
          >
            <Minus aria-hidden size={16} />
          </button>
          <input
            id={id}
            type="number"
            inputMode="numeric"
            min={MINIMO}
            max={maximo}
            value={cantidad}
            disabled={agotado}
            aria-describedby={enElLimite ? `${id}-limite` : undefined}
            onChange={(evento) => cambiar(Number.parseInt(evento.target.value, 10))}
            className="h-12 w-12 flex-1 bg-transparent text-center font-semibold text-marino-oscuro tabular-nums [appearance:textfield] disabled:opacity-40 sm:flex-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
          />
          <button
            type="button"
            aria-label="Añadir una unidad"
            onClick={() => cambiar(cantidad + 1)}
            disabled={agotado || cantidad >= maximo}
            className={claseBotonCantidad}
          >
            <Plus aria-hidden size={16} />
          </button>
        </div>

        {/* TODO(Día 5): enviar al carrito el id de la variante elegida (?tamano=) y la `cantidad`, nunca solo el id del producto. */}
        <Button variante="secundario" tamano="lg" className="flex-1" disabled={agotado}>
          {agotado ? null : <IconoBolsa tamano={18} />}
          {agotado ? "Agotado" : "Agregar al carrito"}
          <span className="sr-only">: {nombre}</span>
        </Button>
      </div>
      <p id={`${id}-limite`} aria-live="polite" className="mt-2 min-h-5 text-xs text-tinta">
        {enElLimite
          ? `Puedes llevar hasta ${maximo} ${plural.select(maximo) === "one" ? "unidad" : "unidades"} de este tamaño.`
          : null}
      </p>
    </div>
  );
}

export function CompraProducto({
  nombre,
  variantes,
  disponibilidad,
}: {
  nombre: string;
  variantes: Variante[];
  disponibilidad: MapaDisponibilidad;
}) {
  const { seleccionada, disponibilidad: actual } = useVarianteElegida(variantes, disponibilidad);
  // La key reinicia la cantidad al cambiar de tamaño.
  return <ControlesCompra key={seleccionada.id} nombre={nombre} disponibilidad={actual} />;
}
