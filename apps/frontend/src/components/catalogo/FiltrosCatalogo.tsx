"use client";

import { ChevronDown, CircleCheck, ShieldCheck, SlidersHorizontal } from "lucide-react";
import { useId, useState, type FormEvent } from "react";

import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { contarFiltrosActivos, esPrecioValido } from "@/lib/catalogo/filtros";
import { useNavegarCatalogo } from "@/lib/catalogo/useNavegarCatalogo";
import type { CategoriaArbol, Tamano } from "@/types/catalogo";

interface PropsFiltrosCatalogo {
  categorias: CategoriaArbol[];
  tamanos: Tamano[];
  enDialogo?: boolean;
  alAplicar?: () => void;
}

const claseLeyenda = "text-xs font-semibold tracking-[0.12em] text-dorado-oscuro uppercase";
const claseOpcion =
  "flex min-h-9 cursor-pointer items-center gap-3 text-sm text-tinta has-checked:font-semibold has-checked:text-marino-oscuro";
const claseMarca = "size-4 shrink-0 accent-marino";

function principalesAbiertas(categorias: CategoriaArbol[], seleccionada?: string) {
  return new Set(
    categorias
      .filter(
        (principal) =>
          principal.slug === seleccionada ||
          principal.subcategorias.some((sub) => sub.slug === seleccionada),
      )
      .map((principal) => principal.slug),
  );
}

export function FiltrosCatalogo({
  categorias,
  tamanos,
  enDialogo = false,
  alAplicar,
}: PropsFiltrosCatalogo) {
  const { actuales, navegar } = useNavegarCatalogo();
  const [categoria, setCategoria] = useState(actuales.categoria ?? "");
  const [tamano, setTamano] = useState(actuales.tamano ?? "");
  const [abiertas, setAbiertas] = useState(() => principalesAbiertas(categorias, actuales.categoria));
  const [precioMin, setPrecioMin] = useState(actuales.precioMin ?? "");
  const [precioMax, setPrecioMax] = useState(actuales.precioMax ?? "");
  const [conDescuento, setConDescuento] = useState(actuales.conDescuento ?? false);
  const [errores, setErrores] = useState<{ min?: string; max?: string }>({});
  const id = useId();
  const activos = contarFiltrosActivos(actuales);

  function aplicar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const min = precioMin.trim();
    const max = precioMax.trim();
    const nuevosErrores: typeof errores = {};
    if (min && !esPrecioValido(min)) nuevosErrores.min = "Escribe un monto como 25 o 99.90.";
    if (max && !esPrecioValido(max)) nuevosErrores.max = "Escribe un monto como 25 o 99.90.";
    if (!nuevosErrores.min && !nuevosErrores.max && min && max && Number(min) > Number(max)) {
      nuevosErrores.min = "El mínimo no puede ser mayor que el máximo.";
    }
    setErrores(nuevosErrores);
    if (nuevosErrores.min || nuevosErrores.max) {
      evento.currentTarget
        .querySelector<HTMLInputElement>(`#${CSS.escape(nuevosErrores.min ? `${id}-min` : `${id}-max`)}`)
        ?.focus();
      return;
    }
    navegar({
      categoria: categoria || undefined,
      tamano: tamano || undefined,
      precioMin: min || undefined,
      precioMax: max || undefined,
      conDescuento,
    });
    alAplicar?.();
  }

  function alternar(slug: string) {
    setAbiertas((anteriores) => {
      const siguientes = new Set(anteriores);
      if (!siguientes.delete(slug)) siguientes.add(slug);
      return siguientes;
    });
  }

  function limpiar() {
    setCategoria("");
    setTamano("");
    setPrecioMin("");
    setPrecioMax("");
    setConDescuento(false);
    setErrores({});
    navegar({ orden: actuales.orden }, { conservar: false });
    alAplicar?.();
  }

  return (
    <form
      onSubmit={aplicar}
      noValidate
      aria-label={enDialogo ? undefined : "Filtrar colección"}
      className={enDialogo ? "" : "rounded-xl border border-transparent bg-blanco p-6 shadow-tarjeta"}
    >
      {enDialogo ? null : (
        <div className="flex items-center justify-between gap-3">
          <p className="flex items-center gap-3 font-serif text-xl leading-tight font-bold text-marino-oscuro">
            <SlidersHorizontal aria-hidden size={18} strokeWidth={1.75} className="text-dorado-oscuro" />
            Filtrar colección
          </p>
          {activos > 0 ? <Badge variante="olivo">Activos: {activos}</Badge> : null}
        </div>
      )}

      <fieldset className={enDialogo ? "" : "mt-6"}>
        <legend className={claseLeyenda}>Categorías</legend>
        <div className="mt-2 flex flex-col">
          <label className={claseOpcion}>
            <input
              type="radio"
              name="categoria"
              value=""
              checked={categoria === ""}
              onChange={() => setCategoria("")}
              className={claseMarca}
            />
            Todas las categorías
          </label>
          {categorias.map((principal) => {
            const opcion = (
              <label className={`${claseOpcion} flex-1`}>
                <input
                  type="radio"
                  name="categoria"
                  value={principal.slug}
                  checked={categoria === principal.slug}
                  onChange={() => setCategoria(principal.slug)}
                  className={claseMarca}
                />
                {principal.nombre}
              </label>
            );
            if (principal.subcategorias.length === 0) {
              return <div key={principal.slug} className="flex">{opcion}</div>;
            }
            const abierta = abiertas.has(principal.slug);
            const idLista = `${id}-${principal.slug}`;
            return (
              <div key={principal.slug}>
                <div className="flex items-center gap-2">
                  {opcion}
                  <button
                    type="button"
                    aria-expanded={abierta}
                    aria-controls={idLista}
                    aria-label={`Subcategorías de ${principal.nombre}`}
                    onClick={() => alternar(principal.slug)}
                    className="-me-2 inline-flex size-9 shrink-0 items-center justify-center rounded-sm text-marino-oscuro transition-colors duration-150 hover:bg-crema"
                  >
                    <ChevronDown
                      aria-hidden
                      size={18}
                      strokeWidth={1.75}
                      className={`motion-safe:transition-[rotate] motion-safe:duration-150 motion-safe:ease-out ${abierta ? "rotate-180" : ""}`}
                    />
                  </button>
                </div>
                <div id={idLista} hidden={!abierta} className="ms-2 flex flex-col border-s border-linea ps-5">
                  {principal.subcategorias.map((sub) => (
                    <label key={sub.slug} className={claseOpcion}>
                      <input
                        type="radio"
                        name="categoria"
                        value={sub.slug}
                        checked={categoria === sub.slug}
                        onChange={() => setCategoria(sub.slug)}
                        className={claseMarca}
                      />
                      {sub.nombre}
                    </label>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </fieldset>

      {tamanos.length > 0 ? (
        <fieldset className="mt-6">
          <legend className={claseLeyenda}>Tamaño</legend>
          <div className="mt-2 grid grid-cols-2 gap-x-4">
            <label className={`${claseOpcion} col-span-2`}>
              <input
                type="radio"
                name="tamano"
                value=""
                checked={tamano === ""}
                onChange={() => setTamano("")}
                className={claseMarca}
              />
              Todos los tamaños
            </label>
            {tamanos.map((opcion) => (
              <label key={opcion.slug} className={claseOpcion}>
                <input
                  type="radio"
                  name="tamano"
                  value={opcion.slug}
                  checked={tamano === opcion.slug}
                  onChange={() => setTamano(opcion.slug)}
                  className={claseMarca}
                />
                {opcion.nombre}
              </label>
            ))}
          </div>
        </fieldset>
      ) : null}

      <fieldset className="mt-6">
        <legend className={claseLeyenda}>Rango de precio</legend>
        <div className="mt-3 grid grid-cols-2 gap-3">
          <Input
            id={`${id}-min`}
            etiqueta="Mínimo"
            name="precio_min"
            inputMode="decimal"
            autoComplete="off"
            placeholder="0"
            value={precioMin}
            onChange={(evento) => setPrecioMin(evento.target.value)}
            icono={<span className="text-sm">S/</span>}
            className="ps-9"
            error={errores.min}
          />
          <Input
            id={`${id}-max`}
            etiqueta="Máximo"
            name="precio_max"
            inputMode="decimal"
            autoComplete="off"
            value={precioMax}
            onChange={(evento) => setPrecioMax(evento.target.value)}
            icono={<span className="text-sm">S/</span>}
            className="ps-9"
            error={errores.max}
          />
        </div>
      </fieldset>

      <fieldset className="mt-6">
        <legend className={claseLeyenda}>Ofertas</legend>
        <label className={`${claseOpcion} mt-2`}>
          <input
            type="checkbox"
            name="con_descuento"
            checked={conDescuento}
            onChange={(evento) => setConDescuento(evento.target.checked)}
            className={claseMarca}
          />
          Solo productos con descuento
        </label>
      </fieldset>

      <div className="mt-8 flex flex-col gap-3">
        <Button type="submit" className="w-full">
          <CircleCheck aria-hidden size={18} strokeWidth={1.75} />
          Aplicar filtros
        </Button>
        <Button variante="outline" className="w-full" onClick={limpiar}>
          Limpiar filtros
        </Button>
      </div>

      {enDialogo ? null : (
        <p className="mt-6 flex gap-3 rounded-lg bg-olivo-suave/40 p-4 text-xs leading-relaxed text-olivo-oscuro">
          <ShieldCheck aria-hidden size={18} strokeWidth={1.75} className="mt-0.5 shrink-0" />
          Cada pesebre y pieza del taller se elabora a mano con acabados tradicionales peruanos.
        </p>
      )}
    </form>
  );
}
