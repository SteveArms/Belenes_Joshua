import { describe, expect, it } from "vitest";

import { nombreRol, tieneCapacidad } from "./acceso";

describe("acceso al panel", () => {
  it("una sección sin capacidad requerida la ve todo el personal", () => {
    expect(tieneCapacidad([], null)).toBe(true);
  });

  it("exige la capacidad de la sección", () => {
    expect(tieneCapacidad(["pedidos.gestionar"], "pedidos.gestionar")).toBe(true);
    expect(tieneCapacidad(["pedidos.gestionar"], "clientes.ver")).toBe(false);
    expect(tieneCapacidad(undefined, "clientes.ver")).toBe(false);
  });

  it("muestra el nombre del primer rol", () => {
    expect(nombreRol(["inventario", "pedidos"])).toBe("Encargado de inventario");
    expect(nombreRol([])).toBe("Personal");
  });
});
