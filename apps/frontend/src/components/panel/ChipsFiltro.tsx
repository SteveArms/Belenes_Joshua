"use client";

import { useEffect, useId, useRef, useState } from "react";

import { IconoChevronAbajo } from "@/components/ui/Iconos";

export interface OpcionFiltro<T extends string> {
  valor: T;
  etiqueta: string;
  contador?: number;
}

interface PropsChipsFiltro<T extends string> {
  /** Nombre del grupo para lectores de pantalla, p. ej. "Filtrar por estado". */
  etiqueta: string;
  opciones: OpcionFiltro<T>[];
  /** Opciones menos usadas, dentro de un menú "Más". */
  opcionesExtra?: OpcionFiltro<T>[];
  seleccionada: T;
  alCambiar: (valor: T) => void;
}

const claseChip =
  "inline-flex min-h-9 items-center gap-2.5 rounded-full px-5 text-sm font-medium tracking-wide whitespace-nowrap transition-colors duration-150";

function clasesEstado(activa: boolean) {
  return activa ? "bg-marino-oscuro text-blanco" : "bg-linea/70 text-tinta hover:bg-linea";
}

function Contenido<T extends string>({ etiqueta, contador }: OpcionFiltro<T>) {
  return (
    <>
      {etiqueta}
      {contador !== undefined && <span className="tabular-nums">{contador}</span>}
    </>
  );
}

export function ChipsFiltro<T extends string>({
  etiqueta,
  opciones,
  opcionesExtra = [],
  seleccionada,
  alCambiar,
}: PropsChipsFiltro<T>) {
  return (
    <div role="group" aria-label={etiqueta} className="flex flex-wrap gap-2">
      {opciones.map((opcion) => {
        const activa = opcion.valor === seleccionada;
        return (
          <button
            key={opcion.valor}
            type="button"
            aria-pressed={activa}
            onClick={() => alCambiar(opcion.valor)}
            className={`${claseChip} ${clasesEstado(activa)}`}
          >
            <Contenido {...opcion} />
          </button>
        );
      })}
      {opcionesExtra.length > 0 && (
        <MenuMas opciones={opcionesExtra} seleccionada={seleccionada} alCambiar={alCambiar} />
      )}
    </div>
  );
}

function MenuMas<T extends string>({
  opciones,
  seleccionada,
  alCambiar,
}: Pick<PropsChipsFiltro<T>, "opciones" | "seleccionada" | "alCambiar">) {
  const id = useId();
  const [abierto, setAbierto] = useState(false);
  const contenedor = useRef<HTMLDivElement>(null);
  const boton = useRef<HTMLButtonElement>(null);
  const elegida = opciones.find((opcion) => opcion.valor === seleccionada);

  useEffect(() => {
    if (!abierto) return;
    function alPulsarFuera(evento: PointerEvent) {
      if (!contenedor.current?.contains(evento.target as Node)) setAbierto(false);
    }
    document.addEventListener("pointerdown", alPulsarFuera);
    return () => document.removeEventListener("pointerdown", alPulsarFuera);
  }, [abierto]);

  function elegir(valor: T) {
    setAbierto(false);
    boton.current?.focus();
    alCambiar(valor);
  }

  return (
    <div
      ref={contenedor}
      className="relative"
      onKeyDown={(evento) => {
        if (evento.key === "Escape" && abierto) {
          setAbierto(false);
          boton.current?.focus();
        }
      }}
    >
      {/* Si la opción elegida está en el menú, el botón la muestra como activa */}
      <button
        ref={boton}
        type="button"
        aria-expanded={abierto}
        aria-controls={`${id}-mas`}
        aria-pressed={Boolean(elegida)}
        onClick={() => setAbierto((valor) => !valor)}
        className={`${claseChip} ${clasesEstado(Boolean(elegida))}`}
      >
        {elegida ? <Contenido {...elegida} /> : "Más"}
        <IconoChevronAbajo tamano={16} className={abierto ? "rotate-180" : ""} />
      </button>
      <ul
        id={`${id}-mas`}
        hidden={!abierto}
        className="absolute start-0 top-full z-30 mt-2 w-max min-w-48 overflow-hidden rounded-lg border border-transparent bg-blanco py-1 shadow-flotante"
      >
        {opciones.map((opcion) => (
          <li key={opcion.valor}>
            <button
              type="button"
              aria-pressed={opcion.valor === seleccionada}
              onClick={() => elegir(opcion.valor)}
              className="flex min-h-10 w-full items-center justify-between gap-6 px-4 text-start text-sm font-medium text-tinta transition-colors duration-150 hover:bg-crema aria-pressed:text-marino-oscuro aria-pressed:font-semibold"
            >
              {opcion.etiqueta}
              {opcion.contador !== undefined && (
                <span className="text-tinta-suave tabular-nums">{opcion.contador}</span>
              )}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
