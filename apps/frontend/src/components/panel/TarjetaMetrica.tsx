import type { ReactNode } from "react";

type TonoValor = "marino" | "dorado" | "peligro";

const TONOS_VALOR: Record<TonoValor, string> = {
  marino: "text-marino-oscuro",
  dorado: "text-dorado-oscuro",
  peligro: "text-peligro",
};

interface PropsTarjetaMetrica {
  etiqueta: string;
  valor: ReactNode;
  /** Texto secundario junto al valor, p. ej. "3 urgentes" o "+14 % vs ayer". */
  detalle?: ReactNode;
  /** Insignia o icono arriba a la derecha. */
  adorno?: ReactNode;
  tono?: TonoValor;
  /** Fondo marino, para la métrica que más importa. */
  destacada?: boolean;
}

export function TarjetaMetrica({
  etiqueta,
  valor,
  detalle,
  adorno,
  tono = "marino",
  destacada = false,
}: PropsTarjetaMetrica) {
  return (
    <section
      className={`flex flex-col justify-between gap-6 rounded-lg border border-transparent p-6 shadow-tarjeta xl:p-8 ${
        destacada ? "bg-marino text-blanco" : "bg-blanco"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <h2
          className={`text-sm font-semibold tracking-[0.12em] uppercase ${destacada ? "text-blanco/85" : "text-tinta"}`}
        >
          {etiqueta}
        </h2>
        {adorno && <div className="shrink-0">{adorno}</div>}
      </div>
      <div className="flex flex-wrap items-end justify-between gap-x-4 gap-y-1">
        <p
          className={`font-serif text-4xl leading-none font-medium tabular-nums ${destacada ? "text-blanco" : TONOS_VALOR[tono]}`}
        >
          {valor}
        </p>
        {detalle && (
          <p className={`text-sm ${destacada ? "text-blanco/85" : "text-tinta"}`}>{detalle}</p>
        )}
      </div>
    </section>
  );
}

/** Icono en un cuadro de color, para el adorno de la tarjeta. */
export function IconoMetrica({ children, tono = "marino" }: { children: ReactNode; tono?: "marino" | "olivo" | "dorado" }) {
  const fondos = {
    marino: "bg-linea text-marino-oscuro",
    olivo: "bg-olivo-suave text-olivo-oscuro",
    dorado: "bg-dorado-suave text-dorado-oscuro",
  };
  return (
    <span className={`inline-flex size-12 items-center justify-center rounded-lg ${fondos[tono]}`}>
      {children}
    </span>
  );
}
