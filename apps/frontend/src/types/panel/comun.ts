/** Listados paginados del panel (?pagina= y ?por_pagina=). */
export interface PaginaPanel<T> {
  count: number;
  total_paginas: number;
  pagina: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

/** Los montos llegan como texto con dos decimales, p. ej. "1480.00". */
export type Monto = string;
