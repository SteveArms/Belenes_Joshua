"use client";

import { Package, ShieldCheck, Truck } from "lucide-react";

import { useVarianteElegida } from "@/lib/catalogo/useVarianteElegida";
import { type MapaDisponibilidad, tieneTamanos } from "@/lib/catalogo/variantes";
import type { Variante } from "@/types/catalogo";

import { medidas } from "./SelectorTamano";

// Mismas promesas que la sección de beneficios del Inicio.
const GARANTIAS = [
  { icono: Package, texto: "Embalaje acolchado para envíos a provincias" },
  { icono: Truck, texto: "Despacho diario a Lima y provincias" },
  { icono: ShieldCheck, texto: "Estructura liviana, no inflamable y libre de moho" },
];

interface PropsFicha {
  variantes: Variante[];
  variante: Variante;
  categoria: string;
}

export function FichaProducto({ variantes, variante, categoria }: PropsFicha) {
  const conTamanos = tieneTamanos(variantes);
  const datos = [
    conTamanos ? { etiqueta: "Tamaño", valor: variante.nombre } : null,
    { etiqueta: "Medidas", valor: medidas(variante) },
    { etiqueta: "Categoría", valor: categoria },
    { etiqueta: "Código", valor: variante.sku },
  ].filter((dato): dato is { etiqueta: string; valor: string } => Boolean(dato?.valor));

  return (
    <section aria-labelledby="ficha-titulo" className="rounded-lg border border-linea bg-blanco/60 p-5">
      <h2 id="ficha-titulo" className="text-xs font-semibold tracking-[0.12em] text-dorado-oscuro uppercase">
        Detalles de la pieza
      </h2>
      <dl className="mt-4 grid grid-cols-2 gap-x-6 gap-y-4">
        {datos.map(({ etiqueta, valor }) => (
          <div key={etiqueta}>
            <dt className="text-xs text-tinta">{etiqueta}</dt>
            <dd className="mt-0.5 text-sm font-medium break-words text-marino-oscuro tabular-nums">
              {valor}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

export function FichaElegida({
  variantes,
  disponibilidad,
  categoria,
}: {
  variantes: Variante[];
  disponibilidad: MapaDisponibilidad;
  categoria: string;
}) {
  const { seleccionada } = useVarianteElegida(variantes, disponibilidad);
  return <FichaProducto variantes={variantes} variante={seleccionada} categoria={categoria} />;
}

export function GarantiasCompra() {
  return (
    <ul className="grid gap-3 sm:grid-cols-3">
      {GARANTIAS.map(({ icono: Icono, texto }) => (
        <li
          key={texto}
          className="flex items-center gap-3 rounded-lg border border-linea bg-blanco/60 p-3 text-xs leading-snug text-tinta sm:flex-col sm:text-center"
        >
          <Icono aria-hidden size={18} strokeWidth={1.75} className="shrink-0 text-dorado-oscuro" />
          {texto}
        </li>
      ))}
    </ul>
  );
}
