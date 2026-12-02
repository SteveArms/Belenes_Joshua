import type { ComponentType } from "react";

import {
  IconoAlmacen,
  IconoArchivo,
  IconoCasa,
  IconoCorreo,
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
  /** Muestra cuántos mensajes de contacto siguen sin abrir. */
  conContador?: boolean;
}

export const SECCIONES_PANEL: SeccionPanel[] = [
  { href: "/panel", etiqueta: "Inicio", icono: IconoCasa, capacidad: null },
  { href: "/panel/pedidos", etiqueta: "Pedidos", icono: IconoRecibo, capacidad: "pedidos.gestionar" },
  {
    href: "/panel/productos",
    etiqueta: "Productos",
    icono: IconoArchivo,
    capacidad: "catalogo.ver",
  },
  {
    href: "/panel/inventario",
    etiqueta: "Inventario",
    icono: IconoAlmacen,
    capacidad: "inventario.ver",
  },
  { href: "/panel/clientes", etiqueta: "Clientes", icono: IconoUsuarios, capacidad: "clientes.ver" },
  {
    href: "/panel/mensajes",
    etiqueta: "Mensajes",
    icono: IconoCorreo,
    capacidad: "contacto.gestionar",
    conContador: true,
  },
];

export function esSeccionActiva(ruta: string, href: string) {
  if (href === "/panel") return ruta === "/panel";
  return ruta === href || ruta.startsWith(`${href}/`);
}

export interface Miga {
  etiqueta: string;
  /** Sin href: es la página actual. */
  href?: string;
}

const SUBPAGINAS: Record<string, string> = { nuevo: "Nuevo producto" };

/** Migas de pan de la barra superior: "Productos › Editar producto". */
export function migasDePan(ruta: string): Miga[] {
  const seccion = SECCIONES_PANEL.find(({ href }) => esSeccionActiva(ruta, href));
  if (!seccion) return [{ etiqueta: "Panel" }];
  const resto = ruta.slice(seccion.href.length).split("/").filter(Boolean);
  if (resto.length === 0) return [{ etiqueta: seccion.etiqueta }];
  return [
    { etiqueta: seccion.etiqueta, href: seccion.href },
    { etiqueta: SUBPAGINAS[resto[0]] ?? "Editar producto" },
  ];
}
