import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { POST } from "./route";

const { revalidateTag } = vi.hoisted(() => ({ revalidateTag: vi.fn() }));
vi.mock("next/cache", () => ({ revalidateTag }));

function pedir(cuerpo: unknown, secreto: string | null = "secreto-de-prueba") {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (secreto !== null) headers.Authorization = `Bearer ${secreto}`;
  return POST(
    new Request("http://localhost/api/revalidar", {
      method: "POST",
      headers,
      body: typeof cuerpo === "string" ? cuerpo : JSON.stringify(cuerpo),
    }),
  );
}

beforeEach(() => {
  vi.stubEnv("REVALIDACION_SECRETO", "secreto-de-prueba");
  revalidateTag.mockReset();
});

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("POST /api/revalidar", () => {
  it("revalida las etiquetas permitidas con el secreto correcto", async () => {
    const respuesta = await pedir({ tags: ["catalogo", "catalogo"] });
    expect(respuesta.status).toBe(200);
    expect(await respuesta.json()).toEqual({ revalidadas: ["catalogo"] });
    expect(revalidateTag).toHaveBeenCalledTimes(1);
    expect(revalidateTag).toHaveBeenCalledWith("catalogo", { expire: 0 });
  });

  it("revalida la configuración de la tienda", async () => {
    const respuesta = await pedir({ tags: ["configuracion"] });
    expect(respuesta.status).toBe(200);
    expect(revalidateTag).toHaveBeenCalledWith("configuracion", { expire: 0 });
  });

  it("revalida el contenido de Nosotros", async () => {
    const respuesta = await pedir({ tags: ["nosotros"] });
    expect(respuesta.status).toBe(200);
    expect(revalidateTag).toHaveBeenCalledWith("nosotros", { expire: 0 });
  });

  it("rechaza un secreto incorrecto o ausente", async () => {
    for (const secreto of ["otro", null, ""]) {
      const respuesta = await pedir({ tags: ["catalogo"] }, secreto);
      expect(respuesta.status).toBe(401);
    }
    expect(revalidateTag).not.toHaveBeenCalled();
  });

  it("no acepta nada si el frontend no tiene secreto configurado", async () => {
    vi.stubEnv("REVALIDACION_SECRETO", "");
    expect((await pedir({ tags: ["catalogo"] }, "")).status).toBe(401);
  });

  it("rechaza etiquetas desconocidas o un cuerpo inválido", async () => {
    for (const cuerpo of [{ tags: ["usuarios"] }, { tags: [] }, {}, "no es json"]) {
      const respuesta = await pedir(cuerpo);
      expect(respuesta.status).toBe(400);
      expect((await respuesta.json()).error).toBe("datos_invalidos");
    }
    expect(revalidateTag).not.toHaveBeenCalled();
  });
});
