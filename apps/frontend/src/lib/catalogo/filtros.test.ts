import { describe, expect, it } from "vitest";

import { construirConsultaProductos, contarFiltrosActivos, leerFiltros, urlCatalogo } from "./filtros";

describe("leerFiltros", () => {
  it("lee los filtros de la URL", () => {
    expect(
      leerFiltros(
        new URLSearchParams(
          "categoria=luces&precio_min=20&precio_max=99.90&q=estrella&con_descuento=true&orden=precio_asc&pagina=2",
        ),
      ),
    ).toEqual({
      categoria: "luces",
      precioMin: "20",
      precioMax: "99.90",
      busqueda: "estrella",
      conDescuento: true,
      orden: "precio_asc",
      pagina: 2,
    });
  });

  it("descarta valores inválidos en vez de romper la página", () => {
    expect(
      leerFiltros({
        categoria: "<script>",
        precio_min: "abc",
        precio_max: "-5",
        orden: "aleatorio",
        pagina: "0",
        con_descuento: "si",
      }),
    ).toEqual({
      categoria: undefined,
      precioMin: undefined,
      precioMax: undefined,
      busqueda: undefined,
      conDescuento: false,
      orden: undefined,
      pagina: undefined,
    });
  });

  it("acepta parámetros repetidos de searchParams y usa el primero", () => {
    expect(leerFiltros({ categoria: ["luces", "adornos"] }).categoria).toBe("luces");
  });
});

describe("construirConsultaProductos", () => {
  it("sin filtros no añade query string", () => {
    expect(construirConsultaProductos()).toBe("");
    expect(construirConsultaProductos({ orden: "recientes", pagina: 1, busqueda: "  " })).toBe("");
  });

  it("es la inversa de leerFiltros", () => {
    const consulta =
      "?categoria=luces&precio_min=20&precio_max=99.90&q=estrella&con_descuento=true&orden=precio_asc&pagina=2";
    expect(construirConsultaProductos(leerFiltros(new URLSearchParams(consulta)))).toBe(consulta);
    expect(urlCatalogo({ categoria: "luces" })).toBe("/catalogo?categoria=luces");
  });
});

describe("contarFiltrosActivos", () => {
  it("cuenta el rango de precio como un solo filtro y no cuenta el orden", () => {
    expect(
      contarFiltrosActivos({ categoria: "luces", precioMin: "10", precioMax: "50", orden: "nombre" }),
    ).toBe(2);
  });
});
