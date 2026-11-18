import { beforeEach, describe, expect, it, vi } from "vitest";

import {
  actualizarCantidad,
  agregarItem,
  eliminarItem,
  obtenerCarrito,
  vaciarCarrito,
} from "./carrito";
import { api } from "./cliente";
import { asegurarCsrf } from "./usuarios";

vi.mock("./cliente", async (original) => ({
  ...(await original<typeof import("./cliente")>()),
  api: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}));
vi.mock("./usuarios", () => ({ asegurarCsrf: vi.fn() }));

const SIN_LOGIN = { redirigirAlLogin: false };

beforeEach(() => {
  vi.clearAllMocks();
});

describe("API del carrito", () => {
  it("consulta el resumen sin mandar al login", async () => {
    await obtenerCarrito();
    expect(api.get).toHaveBeenCalledWith("carrito/", SIN_LOGIN);
    expect(asegurarCsrf).not.toHaveBeenCalled();
  });

  it("envía la variante y la cantidad, nunca solo el producto", async () => {
    await agregarItem(7, 2);
    expect(asegurarCsrf).toHaveBeenCalled();
    expect(api.post).toHaveBeenCalledWith(
      "carrito/items/",
      { variante_id: 7, cantidad: 2 },
      SIN_LOGIN,
    );
  });

  it("actualiza, elimina y vacía con CSRF", async () => {
    await actualizarCantidad(3, 4);
    await eliminarItem(3);
    await vaciarCarrito();

    expect(api.patch).toHaveBeenCalledWith("carrito/items/3/", { cantidad: 4 }, SIN_LOGIN);
    expect(api.delete).toHaveBeenNthCalledWith(1, "carrito/items/3/", SIN_LOGIN);
    expect(api.delete).toHaveBeenNthCalledWith(2, "carrito/", SIN_LOGIN);
    expect(asegurarCsrf).toHaveBeenCalledTimes(3);
  });
});
