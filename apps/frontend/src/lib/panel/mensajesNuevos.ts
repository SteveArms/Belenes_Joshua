"use client";

import { useSyncExternalStore } from "react";

import { contacto as api } from "@/lib/api/panel";

const INTERVALO_MS = 60_000;

let nuevos: number | null = null;
const oyentes = new Set<() => void>();
let temporizador: ReturnType<typeof setInterval> | undefined;

/** Cambia el contador sin pedirlo, p. ej. con las métricas del inicio. */
export function fijarMensajesNuevos(valor: number) {
  if (valor === nuevos) return;
  nuevos = valor;
  for (const oyente of oyentes) oyente();
}

/** Vuelve a pedir el contador, p. ej. después de abrir o atender un mensaje. */
export async function refrescarMensajesNuevos() {
  try {
    fijarMensajesNuevos((await api.obtenerResumen()).nuevos);
  } catch {
    // Es orientativo: si falla, se conserva el último valor.
  }
}

function siEstaVisible() {
  if (document.visibilityState === "visible") void refrescarMensajesNuevos();
}

// Un solo sondeo compartido, aunque el menú esté montado dos veces (lateral y móvil).
function suscribir(oyente: () => void) {
  oyentes.add(oyente);
  if (oyentes.size === 1) {
    void refrescarMensajesNuevos();
    temporizador = setInterval(siEstaVisible, INTERVALO_MS);
    document.addEventListener("visibilitychange", siEstaVisible);
  }
  return () => {
    oyentes.delete(oyente);
    if (oyentes.size === 0) {
      clearInterval(temporizador);
      document.removeEventListener("visibilitychange", siEstaVisible);
    }
  };
}

const sinSuscripcion = () => () => {};

/** Mensajes de contacto sin abrir; null mientras carga o sin la capacidad. */
export function useMensajesNuevos(activo: boolean) {
  const valor = useSyncExternalStore(
    activo ? suscribir : sinSuscripcion,
    () => nuevos,
    () => null,
  );
  return activo ? valor : null;
}
