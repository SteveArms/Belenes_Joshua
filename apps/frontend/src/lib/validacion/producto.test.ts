import { describe, expect, it } from "vitest";

import { esquemaProducto, generarSlug, type DatosFormularioProducto } from "./producto";

const variante = {
  id: null,
  clave: "a",
  nombre: "Nro 1",
  sku: "",
  precio: "145.00",
  precio_anterior: "",
  alto_cm: "",
  ancho_cm: "",
  activa: true,
};

const base: DatosFormularioProducto = {
  nombre: "Portal rústico",
  slug: "",
  categoria_id: "3",
  descripcion_corta: "",
  descripcion: "",
  disponible_desde: "",
  disponible_hasta: "",
  activo: true,
  es_destacado: false,
  variantes: [variante],
};

function errores(datos: Partial<DatosFormularioProducto>) {
  const resultado = esquemaProducto.safeParse({ ...base, ...datos });
  return resultado.success ? [] : resultado.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`);
}

describe("generarSlug", () => {
  it("quita tildes, espacios y símbolos", () => {
    expect(generarSlug("  Portal Rústico de Belén (Nro 1)! ")).toBe("portal-rustico-de-belen-nro-1");
  });
});

describe("esquemaProducto", () => {
  it("acepta un producto válido", () => {
    expect(errores({})).toEqual([]);
  });

  it("exige un tamaño activo si el producto está activo", () => {
    expect(errores({ variantes: [{ ...variante, activa: false }] })[0]).toMatch(/^variantes: /);
    expect(errores({ activo: false, variantes: [] })).toEqual([]);
  });

  it("valida precios, slug, fechas y tamaños repetidos", () => {
    expect(errores({ variantes: [{ ...variante, precio: "0" }] })[0]).toMatch(/mayor que cero/);
    expect(errores({ variantes: [{ ...variante, precio_anterior: "100" }] })[0]).toMatch(/^variantes.0.precio_anterior/);
    expect(errores({ slug: "Con Espacios" })[0]).toMatch(/^slug/);
    expect(errores({ disponible_desde: "2026-12-31", disponible_hasta: "2026-11-01" })[0]).toMatch(/^disponible_hasta/);
    expect(errores({ variantes: [variante, { ...variante, clave: "b", nombre: "nro 1" }] })[0]).toMatch(/^variantes.1.nombre/);
  });
});
