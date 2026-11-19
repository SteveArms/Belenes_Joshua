import { describe, expect, it } from "vitest";

import { formatearFecha, formatearFechaHora, formatearMedida, formatearPrecio } from "./formato";

describe("formatearPrecio", () => {
  it("usa el símbolo S/, separador de miles y dos decimales", () => {
    expect(formatearPrecio("1234.5")).toMatch(/^S\/\s1,234\.50$/);
  });

  it("acepta el decimal en texto de la API y también números", () => {
    expect(formatearPrecio("29.90")).toMatch(/^S\/\s29\.90$/);
    expect(formatearPrecio(7)).toMatch(/^S\/\s7\.00$/);
  });

  it("no pierde precisión con decimales en texto", () => {
    expect(formatearPrecio("1000000000000000.10")).toMatch(/^S\/\s1,000,000,000,000,000\.10$/);
  });
});

describe("formatearMedida", () => {
  it("quita los decimales que sobran", () => {
    expect(formatearMedida("14.0")).toBe("14");
    expect(formatearMedida("12.5")).toBe("12.5");
  });
});

describe("fechas en hora de Lima", () => {
  it("convierte desde UTC a la hora de Lima", () => {
    const texto = formatearFechaHora("2026-11-20T04:05:00Z");
    expect(texto).toMatch(/jueves/);
    expect(texto).toMatch(/19 de noviembre/);
    expect(texto).toMatch(/11:05/);
  });

  it("da la fecha corta del día en Lima", () => {
    expect(formatearFecha("2026-11-20T03:00:00Z")).toMatch(/19/);
  });
});
