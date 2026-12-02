import { describe, expect, it } from "vitest";

import { enlaceRespuestaCorreo } from "./contacto";

describe("enlaceRespuestaCorreo", () => {
  it("abre el correo con el asunto de respuesta", () => {
    expect(enlaceRespuestaCorreo("ana@correo.pe")).toBe(
      "mailto:ana@correo.pe?subject=Re%3A%20tu%20consulta%20a%20Belenes%20Joshua",
    );
  });

  it("escapa caracteres que romperían el enlace", () => {
    expect(enlaceRespuestaCorreo("ana+tienda@correo.pe")).toBe(
      "mailto:ana%2Btienda@correo.pe?subject=Re%3A%20tu%20consulta%20a%20Belenes%20Joshua",
    );
  });
});
