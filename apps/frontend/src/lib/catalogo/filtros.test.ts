import { describe, expect, it } from "vitest";

import type { CategoriaArbol } from "@/types/catalogo";

import {
  buscarCategoria,
  construirConsultaProductos,
  contarFiltrosActivos,
  leerFiltros,
  urlCatalogo,
  urlProducto,
} from "./filtros";

describe("leerFiltros", () => {
  it("lee los filtros de la URL", () => {
    expect(
      leerFiltros(
        new URLSearchParams(
          "categoria=luces&tamano=nro-1&precio_min=20&precio_max=99.90&q=estrella&con_descuento=true&orden=precio_asc&pagina=2",
        ),
      ),
    ).toEqual({
      categoria: "luces",
      tamano: "nro-1",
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
        tamano: "Nro 1",
        precio_min: "abc",
        precio_max: "-5",
        orden: "aleatorio",
        pagina: "0",
        con_descuento: "si",
      }),
    ).toEqual({
      categoria: undefined,
      tamano: undefined,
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
      "?categoria=luces&tamano=nro-1&precio_min=20&precio_max=99.90&q=estrella&con_descuento=true&orden=precio_asc&pagina=2";
    expect(construirConsultaProductos(leerFiltros(new URLSearchParams(consulta)))).toBe(consulta);
    expect(urlCatalogo({ categoria: "luces" })).toBe("/catalogo?categoria=luces");
  });
});

describe("contarFiltrosActivos", () => {
  it("cuenta el rango de precio como un solo filtro y no cuenta el orden", () => {
    expect(
      contarFiltrosActivos({ categoria: "luces", precioMin: "10", precioMax: "50", orden: "nombre" }),
    ).toBe(2);
    expect(contarFiltrosActivos({ tamano: "nro-0" })).toBe(1);
  });
});

describe("buscarCategoria", () => {
  const categoria = (nombre: string, slug: string) => ({
    id: 0,
    nombre,
    slug,
    descripcion: "",
    imagen: null,
  });
  const arbol: CategoriaArbol[] = [
    { ...categoria("Pesebres", "pesebres"), subcategorias: [] },
    {
      ...categoria("Complementos", "complementos"),
      subcategorias: [categoria("Casas para villa", "casas-para-villa")],
    },
  ];

  it("encuentra principales y subcategorías con su padre", () => {
    expect(buscarCategoria(arbol, "pesebres")).toMatchObject({
      categoria: { nombre: "Pesebres" },
      padre: undefined,
    });
    expect(buscarCategoria(arbol, "casas-para-villa")).toMatchObject({
      categoria: { nombre: "Casas para villa" },
      padre: { slug: "complementos" },
    });
    expect(buscarCategoria(arbol, "no-existe")).toBeUndefined();
    expect(buscarCategoria(arbol)).toBeUndefined();
  });
});

describe("urlProducto", () => {
  it("añade el tamaño solo cuando hay uno", () => {
    expect(urlProducto("casa-colonial")).toBe("/productos/casa-colonial");
    expect(urlProducto("casa-colonial", "nro-1")).toBe("/productos/casa-colonial?tamano=nro-1");
  });
});
