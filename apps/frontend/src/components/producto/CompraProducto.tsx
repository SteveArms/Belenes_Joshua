"use client";

import { Minus, Plus } from "lucide-react";
import { useId, useState } from "react";

import { useCarrito } from "@/components/carrito/CarritoProvider";
import { Button } from "@/components/ui/Button";
import { IconoBolsa, IconoCargando } from "@/components/ui/Iconos";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { useVarianteElegida } from "@/lib/catalogo/useVarianteElegida";
import type { MapaDisponibilidad } from "@/lib/catalogo/variantes";
import type { Variante } from "@/types/catalogo";
import type { DisponibilidadVariante } from "@/types/inventario";

const MINIMO = 1;
// Sin datos de inventario no se limita: el backend valida al comprar.
const MAXIMO_SIN_DATOS = 99;
const plural = new Intl.PluralRules("es-PE");
const ERRORES_DE_CANTIDAD = new Set(["stock_insuficiente", "cantidad_invalida"]);

function unidades(cantidad: number) {
  return `${cantidad} ${plural.select(cantidad) === "one" ? "unidad" : "unidades"}`;
}

function mensajeLimite(maximo: number, enCarrito: number) {
  if (enCarrito === 0) return `Puedes llevar hasta ${unidades(maximo)} de este tamaño.`;
  if (maximo === 0) {
    return `Ya tienes en el carrito todas las unidades disponibles de este tamaño (${enCarrito}).`;
  }
  return `Ya tienes ${unidades(enCarrito)} en el carrito: puedes agregar hasta ${maximo} más.`;
}

const claseBotonCantidad =
  "inline-flex size-12 items-center justify-center text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40";

interface PropsControles {
  nombre: string;
  varianteId: number;
  disponibilidad: DisponibilidadVariante | null;
}

export function ControlesCompra({ nombre, varianteId, disponibilidad }: PropsControles) {
  const { agregar, cantidadEnCarrito } = useCarrito();
  const toast = useToast();
  const [cantidad, setCantidad] = useState(MINIMO);
  const [enviando, setEnviando] = useState(false);
  // Total que el backend admite para esta variante tras un error de stock o de cantidad.
  const [limiteServidor, setLimiteServidor] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const id = useId();

  const enCarrito = cantidadEnCarrito(varianteId);
  const maximoTotal = Math.min(
    disponibilidad?.cantidad_maxima ?? MAXIMO_SIN_DATOS,
    limiteServidor ?? MAXIMO_SIN_DATOS,
  );
  const agotado = disponibilidad?.estado === "agotado" || limiteServidor === 0;
  const maximo = Math.max(0, maximoTotal - enCarrito);
  const sinCupo = !agotado && maximo === 0;
  const cantidadValida = Math.max(MINIMO, Math.min(cantidad, maximo));
  const conLimite = Boolean(disponibilidad) || limiteServidor !== null;
  const enElLimite = conLimite && !agotado && cantidadValida >= maximo;
  const bloqueado = agotado || sinCupo;

  function cambiar(valor: number) {
    setError(null);
    setCantidad(Math.min(maximo, Math.max(MINIMO, Number.isFinite(valor) ? valor : MINIMO)));
  }

  async function agregarAlCarrito() {
    if (enviando || bloqueado) return;
    setEnviando(true);
    setError(null);
    try {
      await agregar(varianteId, cantidadValida);
      setCantidad(MINIMO);
      toast.exito("Agregado al carrito", { accion: { etiqueta: "Ver carrito", href: "/carrito" } });
    } catch (motivo) {
      if (motivo instanceof ErrorApi && ERRORES_DE_CANTIDAD.has(motivo.codigo)) {
        if (motivo.cantidadMaxima !== null) setLimiteServidor(motivo.cantidadMaxima);
        setError(motivo.codigo === "stock_insuficiente" ? motivo.detalle : null);
      } else {
        toast.error(
          motivo instanceof ErrorApi
            ? motivo.detalle
            : "No se pudo agregar al carrito. Revisa tu conexión e inténtalo de nuevo.",
        );
      }
    } finally {
      setEnviando(false);
    }
  }

  const aviso = error ?? (enElLimite || sinCupo ? mensajeLimite(maximo, enCarrito) : null);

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
            disabled={bloqueado || cantidadValida <= MINIMO}
            className={claseBotonCantidad}
          >
            <Minus aria-hidden size={16} />
          </button>
          <input
            id={id}
            type="number"
            inputMode="numeric"
            min={MINIMO}
            max={Math.max(maximo, MINIMO)}
            value={cantidadValida}
            disabled={bloqueado}
            aria-describedby={aviso ? `${id}-limite` : undefined}
            onChange={(evento) => cambiar(Number.parseInt(evento.target.value, 10))}
            className="h-12 w-12 flex-1 bg-transparent text-center font-semibold text-marino-oscuro tabular-nums [appearance:textfield] disabled:opacity-40 sm:flex-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
          />
          <button
            type="button"
            aria-label="Añadir una unidad"
            onClick={() => cambiar(cantidad + 1)}
            disabled={bloqueado || cantidadValida >= maximo}
            className={claseBotonCantidad}
          >
            <Plus aria-hidden size={16} />
          </button>
        </div>

        <Button
          variante="secundario"
          tamano="lg"
          className="flex-1"
          disabled={bloqueado}
          aria-disabled={enviando || undefined}
          onClick={agregarAlCarrito}
        >
          {enviando ? (
            <IconoCargando tamano={18} />
          ) : agotado ? null : (
            <IconoBolsa tamano={18} />
          )}
          {agotado ? "Agotado" : enviando ? "Agregando…" : "Agregar al carrito"}
          <span className="sr-only">: {nombre}</span>
        </Button>
      </div>
      <p
        id={`${id}-limite`}
        aria-live="polite"
        className={`mt-2 min-h-5 text-xs ${error ? "font-semibold text-peligro" : "text-tinta"}`}
      >
        {aviso}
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
  return (
    <ControlesCompra
      key={seleccionada.id}
      nombre={nombre}
      varianteId={seleccionada.id}
      disponibilidad={actual}
    />
  );
}
