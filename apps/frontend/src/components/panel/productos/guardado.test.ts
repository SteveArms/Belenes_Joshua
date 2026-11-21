import { describe, expect, it } from "vitest";

import { aplanarErrores, varianteAApi } from "./guardado";

describe("guardado del producto", () => {
  it("aplana los errores anidados del backend", () => {
    expect(
      aplanarErrores({
        nombre: ["Obligatorio."],
        variantes: [{}, { precio: ["Mayor que cero.", "Dos decimales."] }],
        "variantes.0.sku": ["Repetido."],
      }),
    ).toEqual({
      nombre: "Obligatorio.",
      "variantes.1.precio": "Mayor que cero. Dos decimales.",
      "variantes.0.sku": "Repetido.",
    });
  });

  it("convierte los vacíos en null y el SKU a mayúsculas", () => {
    expect(
      varianteAApi({
        id: null,
        clave: "x",
        nombre: " Nro 1 ",
        sku: " bj-01 ",
        precio: "145.00",
        precio_anterior: "",
        alto_cm: "25",
        ancho_cm: " ",
        activa: true,
      }),
    ).toEqual({
      nombre: "Nro 1",
      sku: "BJ-01",
      precio: "145.00",
      precio_anterior: null,
      alto_cm: "25",
      ancho_cm: null,
      activa: true,
    });
  });
});
