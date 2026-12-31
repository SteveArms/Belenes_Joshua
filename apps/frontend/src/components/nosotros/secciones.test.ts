import { describe, expect, it } from "vitest";

import type { PaginaNosotros } from "@/types/contenido";

import { Equipo } from "./Equipo";
import { FranjaCifras } from "./FranjaCifras";
import { Historia } from "./Historia";
import { LlamadaAccion } from "./LlamadaAccion";
import { ProcesoArtesanal } from "./ProcesoArtesanal";
import { Valores } from "./Valores";

const pagina = {
  titulo: "Nosotros",
  texto_historia: "",
  mision: "",
  vision: "",
  texto_compromiso: "",
  titulo_llamada_accion: "",
  puntos_llamada_accion: [] as string[],
} as PaginaNosotros;

describe("secciones de Nosotros", () => {
  it("sin contenido activo no se muestran", () => {
    expect(Historia({ pagina, datos: [], materiales: [] })).toBeNull();
    expect(ProcesoArtesanal({ pagina, pasos: [] })).toBeNull();
    expect(FranjaCifras({ cifras: [] })).toBeNull();
    expect(Valores({ pagina, valores: [] })).toBeNull();
    expect(Equipo({ pagina, equipo: [], cifras: [] })).toBeNull();
    expect(LlamadaAccion({ pagina, configuracion: null })).toBeNull();
  });

  it("basta un elemento para mostrar la sección", () => {
    const cifra = { id: 1, valor: "+500", etiqueta: "Casas", descripcion: "" };
    expect(FranjaCifras({ cifras: [cifra] })).not.toBeNull();
    expect(Historia({ pagina, datos: [cifra], materiales: [] })).not.toBeNull();
    expect(Valores({ pagina: { ...pagina, mision: "Tallar" }, valores: [] })).not.toBeNull();
  });
});
