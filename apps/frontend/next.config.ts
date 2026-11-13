import type { NextConfig } from "next";

const urlApi = process.env.NEXT_PUBLIC_API_URL;

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  images: {
    // Las imágenes del catálogo las sirve Django en <origen de la API>/media/.
    remotePatterns: urlApi ? [new URL("/media/**", urlApi)] : [],
    // En desarrollo la API vive en localhost, que next/image bloquea por defecto (riesgo de
    // SSRF). En producción la API debe tener un dominio público.
    dangerouslyAllowLocalIP: process.env.NODE_ENV === "development",
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
