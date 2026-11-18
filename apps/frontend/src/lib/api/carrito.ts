import type { ResumenCarrito } from "@/types/carrito";

import { api } from "./cliente";
import { asegurarCsrf } from "./usuarios";

// Sin sesión el carrito sigue funcionando con la cookie de invitado: nunca manda al login.
const OPCIONES = { redirigirAlLogin: false } as const;
const RUTA = "carrito/";

export function obtenerCarrito(opciones?: { signal?: AbortSignal }) {
  return api.get<ResumenCarrito>(RUTA, { ...OPCIONES, ...opciones });
}

export async function agregarItem(varianteId: number, cantidad: number) {
  await asegurarCsrf();
  return api.post<ResumenCarrito>(
    `${RUTA}items/`,
    { variante_id: varianteId, cantidad },
    OPCIONES,
  );
}

export async function actualizarCantidad(itemId: number, cantidad: number) {
  await asegurarCsrf();
  return api.patch<ResumenCarrito>(`${RUTA}items/${itemId}/`, { cantidad }, OPCIONES);
}

export async function eliminarItem(itemId: number) {
  await asegurarCsrf();
  return api.delete<ResumenCarrito>(`${RUTA}items/${itemId}/`, OPCIONES);
}

export async function vaciarCarrito() {
  await asegurarCsrf();
  return api.delete<ResumenCarrito>(RUTA, OPCIONES);
}
