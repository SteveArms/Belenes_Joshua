"use client";

import { useState } from "react";
import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  type TooltipContentProps,
} from "recharts";
import type { NameType, ValueType } from "recharts/types/component/DefaultTooltipContent";

import { formatearPrecio } from "@/lib/formato";
import { formatearDia, formatearSolesCorto } from "@/lib/panel/formato";
import type { MetricaVentas, SerieVentas } from "@/types/panel";

import { Etiqueta } from "../Etiqueta";

type Periodo = 30 | 7;

interface Punto {
  fecha: string;
  total: number;
  promedio: number;
}

const COLOR_BARRA = "var(--color-marino)";
const COLOR_LINEA = "var(--color-dorado-oscuro)";
const COLOR_TEXTO = "var(--color-tinta)";

const PASOS = [50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 25000, 50000];

/** Marcas redondas del eje desde 0, como máximo cinco: [0, 500, 1000, 1500, 2000]. */
export function marcasEje(maximo: number): number[] {
  const paso = PASOS.find((valor) => maximo / valor <= 4) ?? Math.ceil(maximo / 4);
  const tope = Math.max(paso, Math.ceil(maximo / paso) * paso);
  return Array.from({ length: tope / paso + 1 }, (_, indice) => indice * paso);
}

function puntos(serie: SerieVentas): Punto[] {
  // Number solo para dibujar; los montos que se leen salen de la API tal cual.
  return serie.puntos.map(({ fecha, total, promedio_movil }) => ({
    fecha,
    total: Number(total),
    promedio: Number(promedio_movil),
  }));
}

function Detalle({ active, payload }: TooltipContentProps<ValueType, NameType>) {
  if (!active || !payload?.length) return null;
  const punto = payload[0].payload as Punto;
  return (
    <div className="rounded-md border border-transparent bg-blanco px-4 py-3 text-sm text-tinta shadow-flotante">
      <p className="font-semibold text-marino-oscuro">{formatearDia(punto.fecha)}</p>
      <p className="mt-1 tabular-nums">Ingresos: {formatearPrecio(punto.total)}</p>
      <p className="tabular-nums">Promedio móvil: {formatearPrecio(punto.promedio)}</p>
    </div>
  );
}

export function GraficoVentas({ ventas }: { ventas: MetricaVentas }) {
  const [periodo, setPeriodo] = useState<Periodo>(30);
  const serie = periodo === 30 ? ventas.serie_30_dias : ventas.serie_7_dias;
  const datos = puntos(serie);
  const marcas = marcasEje(Math.max(...datos.map((p) => Math.max(p.total, p.promedio)), 0));
  const descripcion = `Ingresos diarios del ${formatearDia(serie.desde)} al ${formatearDia(serie.hasta)}, con su promedio móvil de ${serie.ventana_promedio} días. Total del período: ${formatearPrecio(serie.total)}.`;

  return (
    <section className="rounded-lg border border-transparent bg-blanco p-6 shadow-tarjeta xl:p-9">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Etiqueta>Rendimiento comercial</Etiqueta>
          <h2 className="mt-2 font-serif text-3xl leading-tight font-medium text-balance text-marino-oscuro">
            Ventas de los últimos {periodo} días
          </h2>
        </div>
        <div role="group" aria-label="Período del gráfico" className="flex rounded-md bg-crema p-1">
          {([30, 7] as const).map((dias) => (
            <button
              key={dias}
              type="button"
              aria-pressed={periodo === dias}
              onClick={() => setPeriodo(dias)}
              className={`inline-flex min-h-8 items-center rounded-sm px-5 text-xs font-semibold tracking-[0.12em] uppercase transition-colors duration-150 ${
                periodo === dias ? "bg-marino-oscuro text-blanco" : "text-tinta hover:text-marino-oscuro"
              }`}
            >
              {dias} días
            </button>
          ))}
        </div>
      </div>

      <div className="mt-10 flex flex-wrap items-center gap-x-6 gap-y-2 rounded-md bg-crema px-5 py-3 text-sm text-tinta">
        <span className="inline-flex items-center gap-2">
          <span aria-hidden className="size-3.5 rounded-xs bg-marino" />
          Ingresos diarios (S/)
        </span>
        <span className="inline-flex items-center gap-2">
          <span aria-hidden className="h-0.5 w-4 bg-dorado-oscuro" />
          Promedio móvil
        </span>
        <span className="ms-auto font-semibold tracking-wide text-dorado-oscuro tabular-nums">
          Total período: {formatearPrecio(serie.total)}
        </span>
      </div>

      <div role="img" aria-label={descripcion} className="mt-8 h-80">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={datos} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
              <CartesianGrid vertical={false} stroke="var(--color-linea)" strokeDasharray="4 4" />
              <XAxis dataKey="fecha" hide />
              <YAxis
                ticks={marcas}
                domain={[0, marcas.at(-1) ?? 0]}
                interval={0}
                tickFormatter={formatearSolesCorto}
                tick={{ fill: COLOR_TEXTO, fontSize: 11, letterSpacing: "0.05em" }}
                tickLine={false}
                axisLine={false}
                width={56}
              />
              <Tooltip
                content={Detalle}
                cursor={{ fill: "var(--color-crema)" }}
                isAnimationActive={false}
              />
              <Bar
                dataKey="total"
                fill={COLOR_BARRA}
                radius={[2, 2, 0, 0]}
                maxBarSize={20}
                isAnimationActive={false}
              />
              <Line
                dataKey="promedio"
                type="monotone"
                stroke={COLOR_LINEA}
                strokeWidth={2}
                dot={false}
                activeDot={false}
                isAnimationActive={false}
              />
            </ComposedChart>
        </ResponsiveContainer>
      </div>

      {/* Los mismos datos en texto para lectores de pantalla. El div recorta: una tabla ignora el ancho de sr-only. */}
      <div className="sr-only">
      <table>
        <caption>Ingresos por día</caption>
        <thead>
          <tr>
            <th scope="col">Día</th>
            <th scope="col">Ingresos</th>
            <th scope="col">Promedio móvil</th>
          </tr>
        </thead>
        <tbody>
          {serie.puntos.map((punto) => (
            <tr key={punto.fecha}>
              <th scope="row">{formatearDia(punto.fecha)}</th>
              <td>{formatearPrecio(punto.total)}</td>
              <td>{formatearPrecio(punto.promedio_movil)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </section>
  );
}
