import { describe, expect, it } from "vitest";

import { enlaceGoogleMaps } from "./enlaces";

describe("enlaceGoogleMaps", () => {
  it("usa el enlace configurado en el admin", () => {
    expect(
      enlaceGoogleMaps({
        url_google_maps: "https://maps.app.goo.gl/QY6fuF6o6uwJv4Bt6",
        direccion_local: "Calle Dolores Nro 328",
      }),
    ).toBe("https://maps.app.goo.gl/QY6fuF6o6uwJv4Bt6");
  });

  it("sin enlace, busca la dirección del local en la ciudad", () => {
    expect(enlaceGoogleMaps({ url_google_maps: "", direccion_local: "Calle Dolores Nro 328" })).toBe(
      "https://www.google.com/maps/search/?api=1&query=Calle%20Dolores%20Nro%20328%2C%20Arequipa%2C%20Per%C3%BA",
    );
  });

  it("sin enlace ni dirección no hay botón", () => {
    expect(enlaceGoogleMaps({ url_google_maps: "", direccion_local: "" })).toBeNull();
  });
});
