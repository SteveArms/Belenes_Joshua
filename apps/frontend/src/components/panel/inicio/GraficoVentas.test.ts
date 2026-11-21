import { describe, expect, it, vi } from "vitest";

vi.mock("recharts", () => ({}));

const { marcasEje } = await import("./GraficoVentas");

describe("marcas del eje de ventas", () => {
  it("usa pasos redondos desde cero", () => {
    expect(marcasEje(1650)).toEqual([0, 500, 1000, 1500, 2000]);
    expect(marcasEje(380)).toEqual([0, 100, 200, 300, 400]);
  });

  it("sin ventas deja una sola franja", () => {
    expect(marcasEje(0)).toEqual([0, 50]);
  });
});
