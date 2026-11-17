import { describe, expect, it } from "vitest";

import { formatearMedida, formatearPrecio } from "./formato";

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
