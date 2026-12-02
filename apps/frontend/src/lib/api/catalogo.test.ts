import { beforeEach, describe, expect, it, vi } from "vitest";

import { listarProductos, obtenerProducto } from "./catalogo";
import { api, ErrorApi } from "./cliente";

vi.mock("next/cache", () => ({ cacheLife: vi.fn(), cacheTag: vi.fn() }));
vi.mock("./cliente", async (original) => ({
  ...(await original<typeof import("./cliente")>()),
  api: { get: vi.fn() },
}));

const get = vi.mocked(api.get);

beforeEach(() => {
  get.mockReset();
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

describe("caché de las lecturas públicas", () => {
  it("etiqueta también el fetch para que revalidateTag lo renueve", async () => {
    get.mockResolvedValueOnce({ count: 0, results: [] });
    await listarProductos();
    expect(get).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({ next: expect.objectContaining({ tags: ["catalogo"] }) }),
    );
  });
});
