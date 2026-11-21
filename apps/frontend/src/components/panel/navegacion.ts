import type { ComponentType } from "react";

import {
  IconoAlmacen,
  IconoArchivo,
  IconoCasa,
  IconoRecibo,
  IconoUsuarios,
} from "@/components/ui/Iconos";
import type { Capacidad } from "@/types/panel";

export interface SeccionPanel {
  href: string;
  etiqueta: string;
  icono: ComponentType<{ tamano?: number }>;
  /** null: la ve todo el personal. */
  capacidad: Capacidad | null;
}

export const SECCIONES_PANEL: SeccionPanel[] = [
  { href: "/panel", etiqueta: "Inicio", icono: IconoCasa, capacidad: null },
  { href: "/panel/pedidos", etiqueta: "Pedidos", icono: IconoRecibo, capacidad: "pedidos.gestionar" },
  {
    href: "/panel/productos",
    etiqueta: "Productos",
    icono: IconoArchivo,
    capacidad: "catalogo.gestionar",
  },
  {
    href: "/panel/inventario",
    etiqueta: "Inventario",
    icono: IconoAlmacen,
    capacidad: "inventario.gestionar",
  },
  { href: "/panel/clientes", etiqueta: "Clientes", icono: IconoUsuarios, capacidad: "clientes.ver" },
];

export function esSeccionActiva(ruta: string, href: string) {
  if (href === "/panel") return ruta === "/panel";
  return ruta === href || ruta.startsWith(`${href}/`);
}
