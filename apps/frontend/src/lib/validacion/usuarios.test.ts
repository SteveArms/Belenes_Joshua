import { describe, expect, it } from "vitest";

import { esquemaDireccion, esquemaLogin, esquemaPerfil, esquemaRegistro } from "./usuarios";

const registroValido = {
  first_name: "Ana",
  last_name: "Pérez",
  email: "ana@ejemplo.com",
  password: "Navidad2026",
  confirmacion: "Navidad2026",
};

function errorEn(resultado: { success: boolean; error?: { issues: { path: PropertyKey[] }[] } }, campo: string) {
  return resultado.error?.issues.some((issue) => issue.path[0] === campo) ?? false;
}

describe("esquemaLogin", () => {
  it("acepta credenciales completas y recorta el email", () => {
    const resultado = esquemaLogin.safeParse({ email: "  ana@ejemplo.com ", password: "x" });
    expect(resultado.success).toBe(true);
    expect(resultado.data?.email).toBe("ana@ejemplo.com");
  });

  it("rechaza un email mal formado", () => {
    const resultado = esquemaLogin.safeParse({ email: "ana", password: "x" });
    expect(errorEn(resultado, "email")).toBe(true);
  });
});

describe("celular del registro", () => {
  it("es opcional y se guarda con 9 dígitos", () => {
    expect(esquemaRegistro.parse(registroValido).telefono).toBe("");
    expect(esquemaRegistro.parse({ ...registroValido, telefono: "+51 987 654 321" }).telefono).toBe(
      "987654321",
    );
  });

  it("rechaza un número que no es celular peruano", () => {
    const resultado = esquemaRegistro.safeParse({ ...registroValido, telefono: "812345678" });
    expect(errorEn(resultado, "telefono")).toBe(true);
  });
});

describe("esquemaRegistro", () => {
  it("acepta un registro válido", () => {
    expect(esquemaRegistro.safeParse(registroValido).success).toBe(true);
  });

  it("rechaza contraseñas cortas o solo numéricas", () => {
    for (const password of ["corta", "12345678"]) {
      const resultado = esquemaRegistro.safeParse({ ...registroValido, password, confirmacion: password });
      expect(errorEn(resultado, "password")).toBe(true);
    }
  });

  it("marca la confirmación si no coincide", () => {
    const resultado = esquemaRegistro.safeParse({ ...registroValido, confirmacion: "Otra2026" });
    expect(errorEn(resultado, "confirmacion")).toBe(true);
  });
});

describe("teléfonos", () => {
  it("el perfil permite dejar el teléfono vacío", () => {
    const resultado = esquemaPerfil.safeParse({ first_name: "Ana", last_name: "Pérez", telefono: "" });
    expect(resultado.success).toBe(true);
  });

  it("la dirección exige un teléfono válido", () => {
    const direccion = {
      nombre_destinatario: "Ana",
      direccion: "Av. Siempre Viva 742",
      ciudad: "Lima",
      departamento: "Lima",
      referencia: "",
      es_principal: false,
    };
    expect(esquemaDireccion.safeParse({ ...direccion, telefono: "+51 987-654-321" }).success).toBe(true);
    expect(errorEn(esquemaDireccion.safeParse({ ...direccion, telefono: "abc" }), "telefono")).toBe(true);
  });
});
