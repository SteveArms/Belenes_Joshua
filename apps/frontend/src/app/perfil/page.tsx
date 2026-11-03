import type { Metadata } from "next";

import { PanelPerfil } from "@/components/perfil/PanelPerfil";

// Ruta protegida por src/proxy.ts; la sesión real la valida el backend.
export const metadata: Metadata = {
  title: "Mi perfil · Belenes Joshua",
  robots: { index: false, follow: false },
};

export default function PaginaPerfil() {
  return <PanelPerfil />;
}
