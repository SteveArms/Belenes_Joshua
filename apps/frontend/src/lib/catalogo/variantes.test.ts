import { describe, expect, it } from "vitest";

import type { Variante } from "@/types/catalogo";

import { elegirVariante, estaAgotada } from "./variantes";

const variante = (id: number, slug: string): Variante => ({
  id,
  nombre: slug,
  slug,
  sku: slug,
  precio: "10.00",
  precio_anterior: null,
  porcentaje_descuento: null,
  alto_cm: null,
  ancho_cm: null,
});

const variantes = [variante(1, "nro-0"), variante(2, "nro-1"), variante(3, "nro-2")];
const agotada = (id: number) => ({ variante_id: id, estado: "agotado" as const, cantidad_maxima: 0 });
const disponible = (id: number) => ({
  variante_id: id,
  estado: "disponible" as const,
  cantidad_maxima: 10,
});

describe("elegirVariante", () => {
  const mapa = { 1: agotada(1), 2: disponible(2), 3: agotada(3) };

  it("respeta la de la URL aunque esté agotada", () => {
    expect(elegirVariante(variantes, "nro-2", mapa).id).toBe(3);
  });

  it("sin URL elige la primera con stock", () => {
    expect(elegirVariante(variantes, null, mapa).id).toBe(2);
    expect(elegirVariante(variantes, "no-existe", mapa).id).toBe(2);
  });

  it("si todas están agotadas o no hay datos de stock, elige la primera", () => {
    expect(elegirVariante(variantes, null, { 1: agotada(1), 2: agotada(2), 3: agotada(3) }).id).toBe(1);
    expect(elegirVariante(variantes, null, null).id).toBe(1);
  });

  it("sin datos de stock nada cuenta como agotado", () => {
    expect(estaAgotada(variantes[0], null)).toBe(false);
    expect(estaAgotada(variantes[0], mapa)).toBe(true);
  });
});
