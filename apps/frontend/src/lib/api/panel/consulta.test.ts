import { describe, expect, it } from "vitest";

import { construirConsulta } from "./consulta";

describe("construirConsulta", () => {
  it("omite los filtros vacíos y convierte booleanos y números", () => {
    expect(
      construirConsulta({ q: "casa colonial", estado: "", pagina: 2, activo: false, x: undefined }),
    ).toBe("?q=casa+colonial&pagina=2&activo=false");
  });

  it("devuelve una cadena vacía sin filtros", () => {
    expect(construirConsulta()).toBe("");
    expect(construirConsulta({ q: "" })).toBe("");
  });
});
