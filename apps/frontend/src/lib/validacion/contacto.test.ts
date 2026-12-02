import { describe, expect, it } from "vitest";

import { esquemaContacto, MAX_MENSAJE } from "./contacto";

const valido = {
  nombre: " Ana Quispe ",
  email: "ana@ejemplo.com",
  telefono: "",
  asunto: "pedido",
  mensaje: "¿Cuándo llega mi pedido?",
  sitio_web: "",
};

function camposConError(datos: unknown) {
  const resultado = esquemaContacto.safeParse(datos);
  return resultado.success ? [] : resultado.error.issues.map((issue) => issue.path[0]);
}

describe("esquemaContacto", () => {
  it("acepta un mensaje válido sin teléfono y recorta el nombre", () => {
    const resultado = esquemaContacto.safeParse(valido);
    expect(resultado.success).toBe(true);
    expect(resultado.data?.nombre).toBe("Ana Quispe");
  });

  it("normaliza el celular", () => {
    const resultado = esquemaContacto.safeParse({ ...valido, telefono: "+51 987 654 321" });
    expect(resultado.data?.telefono).toBe("987654321");
  });

  it("marca cada campo inválido", () => {
    const errores = camposConError({
      ...valido,
      nombre: "  ",
      email: "ana",
      telefono: "12345",
      asunto: "",
      mensaje: "x".repeat(MAX_MENSAJE + 1),
    });
    expect(errores.sort()).toEqual(["asunto", "email", "mensaje", "nombre", "telefono"]);
  });
});
