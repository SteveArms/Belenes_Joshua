import { describe, expect, it } from "vitest";

import { numeroRomano, resumir, separarParrafos } from "./texto";

describe("resumir", () => {
  it("deja igual un texto corto y une sus líneas", () => {
    expect(resumir("Hecho\n\n a mano ")).toBe("Hecho a mano");
  });

  it("recorta con puntos suspensivos sin pasar del máximo", () => {
    const resumen = resumir("palabra ".repeat(40), 50);
    expect(resumen.length).toBeLessThanOrEqual(50);
    expect(resumen.endsWith("…")).toBe(true);
  });
});

describe("separarParrafos", () => {
  it("separa por líneas en blanco, también con saltos de Windows", () => {
    expect(separarParrafos("Uno\r\n\r\nDos\n\n\nTres\n")).toEqual(["Uno", "Dos", "Tres"]);
  });

  it("un texto vacío no tiene párrafos", () => {
    expect(separarParrafos("  ")).toEqual([]);
  });
});

describe("numeroRomano", () => {
  it("numera los valores de la marca", () => {
    expect([1, 2, 3, 4, 5, 6, 9, 14].map(numeroRomano)).toEqual([
      "I", "II", "III", "IV", "V", "VI", "IX", "XIV",
    ]);
  });
});
