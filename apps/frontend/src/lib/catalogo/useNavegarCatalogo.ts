"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useTransition } from "react";

import type { FiltrosProductos } from "@/types/catalogo";

import { leerFiltros, urlCatalogo } from "./filtros";

export function useNavegarCatalogo() {
  const router = useRouter();
  const parametros = useSearchParams();
  const [pendiente, iniciarTransicion] = useTransition();
  const actuales = leerFiltros(parametros);

  function navegar(cambios: FiltrosProductos, { conservar = true } = {}) {
    const siguientes = { ...(conservar ? actuales : {}), ...cambios, pagina: cambios.pagina };
    iniciarTransicion(() => router.push(urlCatalogo(siguientes), { scroll: false }));
  }

  return { actuales, navegar, pendiente };
}
