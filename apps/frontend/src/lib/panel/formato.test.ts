import { describe, expect, it } from "vitest";

import {
  formatearDia,
  formatearHora,
  formatearMesAnio,
  formatearSolesCorto,
  formatearTelefono,
  formatearTelefonoPeru,
  formatearVariacion,
} from "./formato";

describe("formatos del panel", () => {
  it("hora de Lima en 24 h", () => {
    expect(formatearHora(new Date("2026-11-20T19:30:00Z"))).toBe("14:30");
  });

  it("día de la serie sin desfase de zona horaria", () => {
    expect(formatearDia("2026-11-01")).toMatch(/^1 nov/);
  });

  it("teléfono en grupos de tres", () => {
    expect(formatearTelefono("958412309")).toBe("958 412 309");
    expect(formatearTelefono("+51 958")).toBe("+51 958");
  });

  it("montos cortos del eje", () => {
    expect(formatearSolesCorto(2000)).toBe("S/ 2k");
    expect(formatearSolesCorto(1500)).toBe("S/ 1.5k");
    expect(formatearSolesCorto(500)).toBe("S/ 500");
  });

  it("variación con signo", () => {
    expect(formatearVariacion(14)).toBe("+14 %");
    expect(formatearVariacion(-3.5)).toBe("−3.5 %");
    expect(formatearVariacion(0)).toBe("0 %");
  });

  it("teléfono con prefijo de Perú", () => {
    expect(formatearTelefonoPeru("987654321")).toBe("+51 987 654 321");
    expect(formatearTelefonoPeru("+51 987-654-321")).toBe("+51 987 654 321");
    expect(formatearTelefonoPeru("01 445 5566")).toBe("01 445 5566");
  });

  it("mes y año en hora de Lima", () => {
    expect(formatearMesAnio("2024-11-15T12:00:00Z")).toBe("noviembre de 2024");
  });
});
