"use client";

export interface OpcionFiltro<T extends string> {
  valor: T;
  etiqueta: string;
  contador?: number;
}

interface PropsChipsFiltro<T extends string> {
  /** Nombre del grupo para lectores de pantalla, p. ej. "Filtrar por estado". */
  etiqueta: string;
  opciones: OpcionFiltro<T>[];
  seleccionada: T;
  alCambiar: (valor: T) => void;
}

export function ChipsFiltro<T extends string>({
  etiqueta,
  opciones,
  seleccionada,
  alCambiar,
}: PropsChipsFiltro<T>) {
  return (
    <div role="group" aria-label={etiqueta} className="flex flex-wrap gap-2">
      {opciones.map(({ valor, etiqueta: texto, contador }) => {
        const activa = valor === seleccionada;
        return (
          <button
            key={valor}
            type="button"
            aria-pressed={activa}
            onClick={() => alCambiar(valor)}
            className={`inline-flex min-h-9 items-center gap-2.5 rounded-full px-5 text-sm font-medium tracking-wide transition-colors duration-150 ${
              activa ? "bg-marino-oscuro text-blanco" : "bg-linea/70 text-tinta hover:bg-linea"
            }`}
          >
            {texto}
            {contador !== undefined && <span className="tabular-nums">{contador}</span>}
          </button>
        );
      })}
    </div>
  );
}
