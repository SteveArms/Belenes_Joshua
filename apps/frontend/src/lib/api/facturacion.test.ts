import { beforeEach, describe, expect, it, vi } from "vitest";

import type { DatosPedido } from "@/types/facturacion";

import { api } from "./cliente";
import { crearPedido, obtenerCotizacion } from "./facturacion";
import { asegurarCsrf } from "./usuarios";

vi.mock("./cliente", async (original) => ({
  ...(await original<typeof import("./cliente")>()),
  api: { get: vi.fn(), post: vi.fn() },
}));
vi.mock("./usuarios", () => ({ asegurarCsrf: vi.fn() }));

const DATOS: DatosPedido = {
  nombre_completo: "Ana Quispe",
  telefono: "987654321",
  email: "",
  notas: "",
  metodo_entrega: "recojo_local",
  direccion: "",
  distrito: "",
  referencia: "",
};

beforeEach(() => {
  vi.clearAllMocks();
});

describe("API de facturación", () => {
  it("pide la cotización sin mandar al login", async () => {
    await obtenerCotizacion();
    expect(api.get).toHaveBeenCalledWith("facturacion/cotizacion/", { redirigirAlLogin: false });
  });

  it("crea el pedido con el token CSRF listo", async () => {
    await crearPedido(DATOS);
    expect(asegurarCsrf).toHaveBeenCalledOnce();
    expect(api.post).toHaveBeenCalledWith("facturacion/pedidos/", DATOS);
  });
});
