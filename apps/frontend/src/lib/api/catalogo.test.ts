import { beforeEach, describe, expect, it, vi } from "vitest";

import { construirConsultaProductos, listarProductos, obtenerProducto } from "./catalogo";
import { api, ErrorApi } from "./cliente";

vi.mock("next/cache", () => ({ cacheLife: vi.fn() }));
vi.mock("./cliente", async (original) => ({
  ...(await original<typeof import("./cliente")>()),
  api: { get: vi.fn() },
}));

const get = vi.mocked(api.get);

beforeEach(() => {
  get.mockReset();
});

describe("construirConsultaProductos", () => {
  it("sin filtros no añade query string", () => {
    expect(construirConsultaProductos()).toBe("");
    expect(construirConsultaProductos({ orden: "recientes", pagina: 1, busqueda: "  " })).toBe("");
  });

  it("traduce los filtros a los nombres de la API", () => {
    expect(
      construirConsultaProductos({
        categoria: "luces",
        precioMin: "20",
        precioMax: "99.90",
        busqueda: " estrella ",
        conDescuento: true,
        orden: "precio_asc",
        pagina: 2,
      }),
    ).toBe(
      "?categoria=luces&precio_min=20&precio_max=99.90&q=estrella&con_descuento=true&orden=precio_asc&pagina=2",
    );
  });
});

describe("lecturas del catálogo", () => {
  it("devuelve los datos cuando la API responde", async () => {
    get.mockResolvedValueOnce({ count: 0, results: [] });
    await expect(listarProductos({ categoria: "luces" })).resolves.toEqual({
      ok: true,
      datos: { count: 0, results: [] },
    });
    expect(get).toHaveBeenCalledWith("catalogo/productos/?categoria=luces", expect.anything());
  });

  it("no lanza si la API falla: devuelve el código y el estado HTTP", async () => {
    get.mockRejectedValueOnce(new ErrorApi("producto_no_encontrado", "No existe.", 404));
    await expect(obtenerProducto("no-existe")).resolves.toEqual({
      ok: false,
      error: "producto_no_encontrado",
      estadoHttp: 404,
    });

    get.mockRejectedValueOnce(new TypeError("fallo inesperado"));
    await expect(obtenerProducto("x")).resolves.toMatchObject({ ok: false, estadoHttp: 0 });
  });
});
