import { ChevronLeft, ChevronRight } from "lucide-react";
import Link from "next/link";

interface PropsPaginacion {
  pagina: number;
  totalPaginas: number;
  total: number;
  porPagina: number;
  hrefPagina: (pagina: number) => string;
}

function paginasVisibles(pagina: number, total: number): (number | "…")[] {
  if (total <= 7) return Array.from({ length: total }, (_, indice) => indice + 1);
  const cercanas = [1, total, pagina - 1, pagina, pagina + 1].filter((n) => n >= 1 && n <= total);
  const ordenadas = [...new Set(cercanas)].sort((a, b) => a - b);
  return ordenadas.flatMap((numero, indice) =>
    indice > 0 && numero - ordenadas[indice - 1] > 1 ? (["…", numero] as const) : [numero],
  );
}

const claseControl =
  "inline-flex min-h-10 min-w-10 items-center justify-center gap-1 rounded-sm px-3 text-sm font-semibold tabular-nums";

export function Paginacion({ pagina, totalPaginas, total, porPagina, hrefPagina }: PropsPaginacion) {
  const desde = (pagina - 1) * porPagina + 1;
  const hasta = Math.min(pagina * porPagina, total);

  return (
    <nav
      aria-label="Paginación"
      className="mt-10 flex flex-col items-center gap-4 rounded-lg border border-transparent bg-blanco px-5 py-4 shadow-tarjeta sm:flex-row sm:justify-between"
    >
      <p className="text-sm text-tinta">
        Mostrando productos{" "}
        <strong className="font-semibold text-marino-oscuro tabular-nums">
          {desde}–{hasta}
        </strong>{" "}
        de <span className="tabular-nums">{total}</span>
      </p>

      {totalPaginas > 1 ? (
        <ul className="flex flex-wrap items-center justify-center gap-2">
          <li>
            {pagina > 1 ? (
              <Link
                href={hrefPagina(pagina - 1)}
                className={`${claseControl} bg-crema text-tinta uppercase hover:bg-linea`}
              >
                <ChevronLeft aria-hidden size={16} className="rtl:-scale-x-100" />
                Anterior
              </Link>
            ) : null}
          </li>
          {paginasVisibles(pagina, totalPaginas).map((numero, indice) =>
            numero === "…" ? (
              <li key={`salto-${indice}`} aria-hidden className="px-1 text-tinta">
                …
              </li>
            ) : (
              <li key={numero}>
                <Link
                  href={hrefPagina(numero)}
                  aria-current={numero === pagina ? "page" : undefined}
                  aria-label={`Página ${numero}`}
                  className={`${claseControl} ${
                    numero === pagina
                      ? "bg-marino-oscuro text-blanco"
                      : "bg-crema text-marino-oscuro hover:bg-linea"
                  }`}
                >
                  {numero}
                </Link>
              </li>
            ),
          )}
          <li>
            {pagina < totalPaginas ? (
              <Link
                href={hrefPagina(pagina + 1)}
                className={`${claseControl} bg-crema text-tinta uppercase hover:bg-linea`}
              >
                Siguiente
                <ChevronRight aria-hidden size={16} className="rtl:-scale-x-100" />
              </Link>
            ) : null}
          </li>
        </ul>
      ) : null}
    </nav>
  );
}
