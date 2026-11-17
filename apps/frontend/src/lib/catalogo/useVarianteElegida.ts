"use client";

import { useSearchParams } from "next/navigation";

import type { Variante } from "@/types/catalogo";

import { elegirVariante, type MapaDisponibilidad } from "./variantes";

export function useVarianteElegida(variantes: Variante[], disponibilidad: MapaDisponibilidad) {
  const seleccionada = elegirVariante(variantes, useSearchParams().get("tamano"), disponibilidad);

  function elegir(variante: Variante) {
    const url = new URL(window.location.href);
    url.searchParams.set("tamano", variante.slug);
    window.history.replaceState(null, "", url);
  }

  return { seleccionada, disponibilidad: disponibilidad?.[seleccionada.id] ?? null, elegir };
}
