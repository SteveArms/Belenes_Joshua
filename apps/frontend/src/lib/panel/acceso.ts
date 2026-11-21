import type { Capacidad, Rol } from "@/types/panel";

export const NOMBRES_ROL: Record<Rol, string> = {
  administrador: "Administrador",
  catalogo: "Encargado de catálogo",
  inventario: "Encargado de inventario",
  pedidos: "Encargado de pedidos",
};

/** Nombre del rol para la barra superior; con varios roles, el primero. */
export function nombreRol(roles: Rol[]): string {
  return roles.length ? NOMBRES_ROL[roles[0]] : "Personal";
}

export function tieneCapacidad(
  capacidades: readonly Capacidad[] | undefined,
  requerida: Capacidad | null,
): boolean {
  return requerida === null || (capacidades ?? []).includes(requerida);
}
