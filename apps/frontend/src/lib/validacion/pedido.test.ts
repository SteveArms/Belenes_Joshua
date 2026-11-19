import { describe, expect, it } from "vitest";

import { esquemaPedido } from "./pedido";
import { normalizarCelular } from "./usuarios";

const BASE = {
  nombre_completo: "Ana Quispe",
  telefono: "987654321",
  email: "",
  notas: "",
  metodo_entrega: "recojo_local" as const,
  direccion: "",
  distrito: "",
  referencia: "",
};

function errores(datos: object) {
  const resultado = esquemaPedido.safeParse({ ...BASE, ...datos });
  return resultado.success ? [] : resultado.error.issues.map((issue) => issue.path.join("."));
}

describe("esquema del pedido", () => {
  it("acepta un recojo sin dirección", () => {
    expect(errores({})).toEqual([]);
  });

  it("exige la dirección completa para el envío", () => {
    expect(errores({ metodo_entrega: "envio_domicilio" })).toEqual([
      "direccion",
      "distrito",
      "referencia",
    ]);
  });

  it("valida el celular peruano", () => {
    expect(errores({ telefono: "887654321" })).toEqual(["telefono"]);
    expect(errores({ telefono: "98765432" })).toEqual(["telefono"]);
    expect(errores({ telefono: "+51 987 654 321" })).toEqual([]);
  });

  it("el correo es opcional pero debe ser válido", () => {
    expect(errores({ email: "ana@correo.pe" })).toEqual([]);
    expect(errores({ email: "ana@" })).toEqual(["email"]);
  });

  it("normaliza el celular", () => {
    expect(normalizarCelular("+51 987-654-321")).toBe("987654321");
    expect(normalizarCelular("987 654 321")).toBe("987654321");
  });
});
