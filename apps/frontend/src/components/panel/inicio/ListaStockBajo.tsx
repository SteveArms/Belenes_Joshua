import Link from "next/link";

import type { VarianteStockBajo } from "@/types/panel";

import { Insignia } from "../EstadoBadge";
import { Etiqueta } from "../Etiqueta";

function nombre({ producto, tamano }: VarianteStockBajo) {
  if (!producto) return "Variante sin producto";
  return tamano && tamano !== "Único" ? `${producto} (${tamano})` : producto;
}

export function ListaStockBajo({ variantes }: { variantes: VarianteStockBajo[] }) {
  return (
    <section className="rounded-lg border border-transparent bg-blanco p-6 shadow-tarjeta sm:p-8">
      <div className="flex items-start justify-between gap-4">
        <div>
          <Etiqueta>Inventario crítico</Etiqueta>
          <h2 className="mt-2 font-serif text-2xl leading-tight font-medium text-balance text-marino-oscuro">
            Stock bajo
          </h2>
        </div>
        <Link
          href="/panel/inventario?estado=bajo"
          className="inline-flex min-h-10 shrink-0 items-center text-sm font-semibold tracking-wide text-dorado-oscuro underline-offset-4 hover:underline"
        >
          Ver inventario
        </Link>
      </div>

      {variantes.length === 0 ? (
        <p className="mt-6 rounded-md bg-crema p-5 text-pretty text-tinta">
          Ninguna variante está por debajo de su mínimo.
        </p>
      ) : (
        <ul className="mt-6 flex flex-col gap-2">
          {variantes.map((variante) => {
            // Rojo si queda menos de la mitad del mínimo.
            const critico = variante.restantes * 2 < variante.minimo;
            const texto = nombre(variante);
            return (
              <li key={variante.variante_id} className="rounded-md bg-crema px-4 py-3">
                <p className="text-pretty text-tinta">{texto}</p>
                <div className="mt-2 flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
                  <p className="flex items-center gap-3 text-sm text-tinta">
                    <Insignia tono={critico ? "peligro" : "aviso"}>
                      {variante.restantes === 1 ? "1 restante" : `${variante.restantes} restantes`}
                    </Insignia>
                    <span className="tabular-nums">Mín. {variante.minimo}</span>
                  </p>
                  <Link
                    href={`/panel/inventario?variante=${variante.variante_id}`}
                    aria-label={`Reponer ${texto}`}
                    className="inline-flex min-h-9 items-center rounded-sm bg-blanco px-3 text-sm font-semibold tracking-wide text-dorado-oscuro shadow-tarjeta transition-colors duration-150 hover:bg-dorado-suave/40"
                  >
                    Reponer
                  </Link>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
