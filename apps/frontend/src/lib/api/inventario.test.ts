import { beforeEach, describe, expect, it, vi } from "vitest";

import { api, ErrorApi } from "./cliente";
import {
  obtenerDisponibilidadVariantes,
  obtenerMapaDisponibilidad,
  obtenerProductosAgotados,
} from "./inventario";

vi.mock("next/cache", () => ({ cacheLife: vi.fn(), cacheTag: vi.fn() }));
vi.mock("./cliente", async (original) => ({
  ...(await original<typeof import("./cliente")>()),
  api: { get: vi.fn() },
}));

const get = vi.mocked(api.get);

beforeEach(() => {
  get.mockReset();
});

describe("disponibilidad del inventario", () => {
  it("pide los ids ordenados y sin repetir en una sola llamada", async () => {
    get.mockResolvedValueOnce([]);
    await obtenerDisponibilidadVariantes([3, 1, 3, 2]);
    expect(get).toHaveBeenCalledTimes(1);
    expect(get).toHaveBeenCalledWith(
      "inventario/disponibilidad/variantes/?ids=1,2,3",
      expect.objectContaining({ next: { revalidate: 30 } }),
    );
  });

  it("no llama a la API sin ids", async () => {
    await expect(obtenerDisponibilidadVariantes([])).resolves.toEqual({ ok: true, datos: [] });
    expect(get).not.toHaveBeenCalled();
  });

  it("si la API falla no marca nada como agotado", async () => {
    get.mockRejectedValueOnce(new ErrorApi("error_del_servidor", "Falló.", 500));
    await expect(obtenerProductosAgotados([1, 2])).resolves.toEqual(new Set());

    get.mockRejectedValueOnce(new TypeError("sin red"));
    await expect(obtenerMapaDisponibilidad([1])).resolves.toBeNull();
  });

  it("devuelve los agotados y el mapa por variante", async () => {
    get.mockResolvedValueOnce([
      { producto_id: 1, agotado: false },
      { producto_id: 2, agotado: true },
    ]);
    await expect(obtenerProductosAgotados([1, 2])).resolves.toEqual(new Set([2]));

    const disponible = { variante_id: 7, estado: "disponible", cantidad_maxima: 10 };
    get.mockResolvedValueOnce([disponible]);
    await expect(obtenerMapaDisponibilidad([7])).resolves.toEqual({ 7: disponible });
  });
});
