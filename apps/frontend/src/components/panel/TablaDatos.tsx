"use client";

import type { ReactNode } from "react";

import { IconoChevronDerecha, IconoChevronIzquierda } from "@/components/ui/Iconos";

export interface ColumnaTabla<T> {
  clave: string;
  encabezado: string;
  celda: (fila: T) => ReactNode;
  /** Columnas numéricas o de montos: alineadas al final. */
  alFinal?: boolean;
  className?: string;
  /** Se oculta con `compacta`, porque el detalle abierto ya la muestra. */
  secundaria?: boolean;
}

export interface PaginacionTabla {
  pagina: number;
  totalPaginas: number;
  alCambiar: (pagina: number) => void;
}

interface PropsTablaDatos<T> {
  /** Nombre de la tabla para lectores de pantalla. */
  titulo: string;
  columnas: ColumnaTabla<T>[];
  filas: T[];
  claveFila: (fila: T) => string | number;
  /** Cabecera de la tarjeta (etiqueta, título y contador). */
  cabecera?: ReactNode;
  /** Pie a la izquierda, p. ej. "Mostrando 5 productos". */
  pie?: ReactNode;
  paginacion?: PaginacionTabla;
  cargando?: boolean;
  /** Se muestra cuando no hay filas. */
  vacio: ReactNode;
  /**
   * Hace seleccionable cada fila. La primera celda se vuelve un botón para que
   * también funcione con teclado; `etiquetaSeleccion` le da su nombre accesible.
   */
  alSeleccionar?: (fila: T) => void;
  etiquetaSeleccion?: (fila: T) => string;
  seleccionada?: string | number | null;
  /** Color de la fila seleccionada: gris en pedidos, dorado en clientes. */
  resaltado?: "crema" | "dorado";
  /** Oculta las columnas secundarias, p. ej. con el detalle abierto al lado. */
  compacta?: boolean;
}

const FILAS_CARGANDO = 5;

export function TablaDatos<T>({
  titulo,
  columnas,
  filas,
  claveFila,
  cabecera,
  pie,
  paginacion,
  cargando = false,
  vacio,
  alSeleccionar,
  etiquetaSeleccion,
  seleccionada = null,
  resaltado = "dorado",
  compacta = false,
}: PropsTablaDatos<T>) {
  const visibles = compacta ? columnas.filter((columna) => !columna.secundaria) : columnas;
  const conPie = pie || (paginacion && paginacion.totalPaginas > 1);

  return (
    <section className="overflow-hidden rounded-lg border border-transparent bg-blanco shadow-tarjeta">
      {cabecera && <div className="px-6 py-5">{cabecera}</div>}

      <div className="relative overflow-x-auto overscroll-x-contain">
        <table aria-busy={cargando} className="w-full border-collapse text-start">
          <caption className="sr-only">{titulo}</caption>
          <thead className="bg-crema">
            <tr>
              {visibles.map((columna) => (
                <th
                  key={columna.clave}
                  scope="col"
                  className={`px-4 py-3 text-xs font-semibold tracking-[0.12em] whitespace-nowrap text-tinta uppercase first:ps-6 last:pe-6 ${
                    columna.alFinal ? "text-end" : "text-start"
                  }`}
                >
                  {columna.encabezado}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {cargando
              ? Array.from({ length: FILAS_CARGANDO }, (_, indice) => (
                  <tr key={indice} aria-hidden>
                    {visibles.map((columna) => (
                      <td key={columna.clave} className="px-4 py-5 first:ps-6 last:pe-6">
                        <span className="block h-3 w-24 rounded-full bg-linea motion-safe:animate-pulse" />
                      </td>
                    ))}
                  </tr>
                ))
              : filas.map((fila) => {
                  const clave = claveFila(fila);
                  const activa = clave === seleccionada;
                  return (
                    <tr
                      key={clave}
                      onClick={alSeleccionar ? () => alSeleccionar(fila) : undefined}
                      className={`border-t border-linea/70 transition-colors duration-150 ${alSeleccionar ? "cursor-pointer" : ""} ${
                        activa
                          ? resaltado === "crema"
                            ? "bg-crema"
                            : "bg-dorado-suave/30"
                          : alSeleccionar
                            ? "hover:bg-crema/60"
                            : ""
                      }`}
                    >
                      {visibles.map((columna, indice) => (
                        <td
                          key={columna.clave}
                          className={`px-4 py-3.5 align-middle text-base text-tinta first:ps-6 last:pe-6 ${
                            columna.alFinal ? "text-end tabular-nums" : ""
                          } ${columna.className ?? ""}`}
                        >
                          {indice === 0 && alSeleccionar ? (
                            <button
                              type="button"
                              aria-pressed={activa}
                              aria-label={etiquetaSeleccion?.(fila)}
                              onClick={(evento) => {
                                evento.stopPropagation();
                                alSeleccionar(fila);
                              }}
                              className="text-start"
                            >
                              {columna.celda(fila)}
                            </button>
                          ) : (
                            columna.celda(fila)
                          )}
                        </td>
                      ))}
                    </tr>
                  );
                })}
          </tbody>
        </table>
      </div>

      {!cargando && filas.length === 0 && <div className="border-t border-linea/70 px-6 py-14">{vacio}</div>}

      {conPie && (
        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-linea/70 px-6 py-3">
          <div className="text-sm text-tinta">{pie}</div>
          {paginacion && paginacion.totalPaginas > 1 && <Paginacion {...paginacion} />}
        </div>
      )}
    </section>
  );
}

function Paginacion({ pagina, totalPaginas, alCambiar }: PaginacionTabla) {
  const claseBoton =
    "inline-flex size-10 items-center justify-center rounded-sm text-marino-oscuro transition-colors duration-150 hover:bg-linea disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:bg-transparent";
  return (
    <nav aria-label="Paginación" className="flex items-center gap-2">
      <button
        type="button"
        aria-label="Página anterior"
        disabled={pagina <= 1}
        onClick={() => alCambiar(pagina - 1)}
        className={claseBoton}
      >
        <IconoChevronIzquierda tamano={18} className="rtl:-scale-x-100" />
      </button>
      <p className="text-sm text-tinta tabular-nums">
        Página {pagina} de {totalPaginas}
      </p>
      <button
        type="button"
        aria-label="Página siguiente"
        disabled={pagina >= totalPaginas}
        onClick={() => alCambiar(pagina + 1)}
        className={claseBoton}
      >
        <IconoChevronDerecha tamano={18} className="rtl:-scale-x-100" />
      </button>
    </nav>
  );
}

interface PropsEstadoVacio {
  titulo: string;
  descripcion?: string;
  accion?: ReactNode;
}

/** Estado vacío: qué es este lugar y cómo llenarlo. */
export function EstadoVacio({ titulo, descripcion, accion }: PropsEstadoVacio) {
  return (
    <div className="flex flex-col items-center text-center">
      <p className="font-serif text-xl font-medium text-marino-oscuro">{titulo}</p>
      {descripcion && <p className="mt-2 max-w-md text-pretty text-tinta">{descripcion}</p>}
      {accion && <div className="mt-5">{accion}</div>}
    </div>
  );
}
