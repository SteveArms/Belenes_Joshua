const PASOS = ["Carrito", "Datos y entrega", "Confirmación"];

export function PasosCompra({ actual }: { actual: number }) {
  return (
    <ol
      aria-label="Pasos del pedido"
      className="flex flex-wrap items-center gap-3 text-xs font-semibold tracking-wider uppercase"
    >
      {PASOS.map((paso, indice) => {
        const esActual = indice === actual;
        return (
          <li
            key={paso}
            aria-current={esActual ? "step" : undefined}
            className="flex items-center gap-3"
          >
            {indice > 0 ? <span aria-hidden className="h-px w-8 bg-linea sm:w-12" /> : null}
            <span
              className={`flex items-center gap-2 ${esActual ? "text-marino-oscuro" : "text-tinta"}`}
            >
              <span
                aria-hidden
                className={`size-2 rounded-full ${indice <= actual ? "bg-dorado-oscuro" : "bg-bruma"}`}
              />
              {indice + 1}. {paso}
            </span>
          </li>
        );
      })}
    </ol>
  );
}
