import { describe, expect, it } from "vitest";

import { esSeccionActiva, migasDePan, SECCIONES_PANEL } from "./navegacion";

describe("esSeccionActiva", () => {
  it("Inicio solo está activo en /panel", () => {
    expect(esSeccionActiva("/panel", "/panel")).toBe(true);
    expect(esSeccionActiva("/panel/pedidos", "/panel")).toBe(false);
  });

  it("una sección incluye sus subpáginas", () => {
    expect(esSeccionActiva("/panel/productos/12", "/panel/productos")).toBe(true);
    expect(esSeccionActiva("/panel/productosx", "/panel/productos")).toBe(false);
  });
});

describe("migasDePan", () => {
  it("una sección es una sola miga sin enlace", () => {
    expect(migasDePan("/panel")).toEqual([{ etiqueta: "Inicio" }]);
    expect(migasDePan("/panel/inventario")).toEqual([{ etiqueta: "Inventario" }]);
  });

  it("las subpáginas enlazan a su sección", () => {
    expect(migasDePan("/panel/productos/nuevo")).toEqual([
      { etiqueta: "Productos", href: "/panel/productos" },
      { etiqueta: "Nuevo producto" },
    ]);
    expect(migasDePan("/panel/productos/12")).toEqual([
      { etiqueta: "Productos", href: "/panel/productos" },
      { etiqueta: "Editar producto" },
    ]);
  });

  it("una ruta desconocida muestra solo el panel", () => {
    expect(migasDePan("/panel-otro")).toEqual([{ etiqueta: "Panel" }]);
  });
});

describe("sección de mensajes", () => {
  it("requiere contacto.gestionar y muestra el contador", () => {
    const mensajes = SECCIONES_PANEL.find(({ href }) => href === "/panel/mensajes");
    expect(mensajes).toMatchObject({ etiqueta: "Mensajes", capacidad: "contacto.gestionar", conContador: true });
    expect(migasDePan("/panel/mensajes")).toEqual([{ etiqueta: "Mensajes" }]);
  });
});
