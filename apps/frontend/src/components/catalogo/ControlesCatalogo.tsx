"use client";

import { ArrowUpDown, SlidersHorizontal } from "lucide-react";
import { useId, useState, type FormEvent } from "react";

import { Dialogo } from "@/components/ui/Dialogo";
import { IconoBuscar } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { contarFiltrosActivos, ORDENES } from "@/lib/catalogo/filtros";
import { useNavegarCatalogo } from "@/lib/catalogo/useNavegarCatalogo";
import type { CategoriaArbol, OrdenProductos, Tamano } from "@/types/catalogo";

import { FiltrosCatalogo } from "./FiltrosCatalogo";

export function BuscadorCatalogo() {
  const { actuales, navegar } = useNavegarCatalogo();
  const [texto, setTexto] = useState(actuales.busqueda ?? "");

  function buscar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    navegar({ busqueda: texto.trim() || undefined });
  }

  return (
    <form role="search" onSubmit={buscar} className="w-full sm:w-72">
      <Input
        etiqueta="Buscar en el catálogo"
        etiquetaOculta
        type="search"
        name="q"
        enterKeyHint="search"
        maxLength={100}
        placeholder="Buscar pesebres, luces…"
        value={texto}
        onChange={(evento) => setTexto(evento.target.value)}
        icono={<IconoBuscar tamano={18} />}
      />
    </form>
  );
}

export function SelectorOrden() {
  const { actuales, navegar } = useNavegarCatalogo();
  const id = useId();

  return (
    <div className="flex min-h-10 min-w-0 flex-1 items-center gap-2 rounded-sm border border-tinta-suave bg-blanco ps-3 sm:flex-none">
      <ArrowUpDown aria-hidden size={16} strokeWidth={1.75} className="shrink-0 text-dorado-oscuro" />
      <label htmlFor={id} className="text-xs font-semibold tracking-wider whitespace-nowrap text-tinta uppercase max-sm:sr-only">
        Ordenar:
      </label>
      <select
        id={id}
        value={actuales.orden ?? "recientes"}
        onChange={(evento) => navegar({ orden: evento.target.value as OrdenProductos })}
        className="min-h-10 min-w-0 flex-1 cursor-pointer rounded-sm bg-transparent pe-3 text-sm font-semibold text-marino-oscuro"
      >
        {ORDENES.map((orden) => (
          <option key={orden.valor} value={orden.valor}>
            {orden.etiqueta}
          </option>
        ))}
      </select>
    </div>
  );
}

export function BotonFiltrosMovil({
  categorias,
  tamanos,
}: {
  categorias: CategoriaArbol[];
  tamanos: Tamano[];
}) {
  const [abierto, setAbierto] = useState(false);
  const { actuales } = useNavegarCatalogo();
  const activos = contarFiltrosActivos(actuales);

  return (
    <>
      <button
        type="button"
        onClick={() => setAbierto(true)}
        className="inline-flex min-h-10 items-center gap-2 rounded-sm border border-marino px-4 text-sm font-semibold tracking-wide text-marino-oscuro uppercase lg:hidden"
      >
        <SlidersHorizontal aria-hidden size={18} strokeWidth={1.75} />
        Filtros
        {activos > 0 ? (
          <span className="inline-flex min-w-5 items-center justify-center rounded-full bg-marino px-1.5 text-xs text-blanco">
            {activos}
            <span className="sr-only"> activos</span>
          </span>
        ) : null}
      </button>
      <Dialogo abierto={abierto} alCerrar={() => setAbierto(false)} titulo="Filtrar colección">
        <FiltrosCatalogo
          categorias={categorias}
          tamanos={tamanos}
          enDialogo
          alAplicar={() => setAbierto(false)}
        />
      </Dialogo>
    </>
  );
}
