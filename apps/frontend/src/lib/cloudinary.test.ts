import { afterEach, describe, expect, it, vi } from "vitest";

const RAIZ = "https://res.cloudinary.com/nube/image/upload";

async function cargarModulo(cloudName: string | undefined = "nube") {
  vi.resetModules();
  vi.stubEnv("NEXT_PUBLIC_CLOUDINARY_CLOUD_NAME", cloudName);
  return import("./cloudinary");
}

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("urlCloudinary", () => {
  it("construye la URL a partir del public_id", async () => {
    const { urlCloudinary } = await cargarModulo();
    expect(urlCloudinary("belenes-joshua/base/hero-pesebre")).toBe(
      `${RAIZ}/belenes-joshua/base/hero-pesebre`,
    );
  });

  it("falla con un mensaje claro si falta el cloud name", async () => {
    const { urlCloudinary } = await cargarModulo("");
    expect(() => urlCloudinary("x")).toThrow("NEXT_PUBLIC_CLOUDINARY_CLOUD_NAME");
  });
});

describe("cargadorCloudinary", () => {
  it("pide el ancho solicitado con formato y calidad automáticos", async () => {
    const { cargadorCloudinary } = await cargarModulo();
    expect(cargadorCloudinary({ src: "belenes-joshua/base/hero-pesebre", width: 640 })).toBe(
      `${RAIZ}/f_auto,q_auto,c_limit,w_640/belenes-joshua/base/hero-pesebre`,
    );
  });

  it("añade la transformación a las URLs completas de nuestra cuenta", async () => {
    const { cargadorCloudinary } = await cargarModulo();
    expect(
      cargadorCloudinary({ src: `${RAIZ}/v1/belenes-joshua/productos/estrella.png`, width: 384 }),
    ).toBe(`${RAIZ}/f_auto,q_auto,c_limit,w_384/v1/belenes-joshua/productos/estrella.png`);
  });

  it("no repite la optimización que ya trae la URL de la API", async () => {
    const { cargadorCloudinary } = await cargarModulo();
    expect(
      cargadorCloudinary({
        src: `${RAIZ}/f_auto,q_auto/v3/belenes-joshua/productos/estrella.png`,
        width: 640,
      }),
    ).toBe(`${RAIZ}/f_auto,q_auto,c_limit,w_640/v3/belenes-joshua/productos/estrella.png`);
  });

  it("deja intactas las URLs de otros dominios", async () => {
    const { cargadorCloudinary } = await cargarModulo();
    const externa = "https://ejemplo.com/foto.png";
    expect(cargadorCloudinary({ src: externa, width: 384 })).toBe(externa);
  });
});

describe("urlImagenParaCompartir", () => {
  it("pide un JPG de 1200×630 para Open Graph", async () => {
    const { urlImagenParaCompartir } = await cargarModulo();
    expect(urlImagenParaCompartir(`${RAIZ}/f_auto,q_auto/v3/belenes-joshua/base/hero-pesebre`)).toBe(
      `${RAIZ}/c_fill,w_1200,h_630,f_jpg,q_auto/v3/belenes-joshua/base/hero-pesebre`,
    );
  });
});
