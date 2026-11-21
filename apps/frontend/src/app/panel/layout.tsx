import type { Metadata } from "next";
import { Suspense, type ReactNode } from "react";

import { CargandoPanel, PlantillaPanel } from "@/components/panel/PlantillaPanel";

export const metadata: Metadata = {
  title: { default: "Panel de administración", template: "%s · Panel | Belenes Joshua" },
  // Ninguna página del panel se indexa ni se guarda en caché de buscadores.
  robots: { index: false, follow: false, nocache: true, googleBot: { index: false, follow: false } },
};

export default function LayoutPanel({ children }: { children: ReactNode }) {
  // La plantilla lee la ruta actual, que en las rutas dinámicas solo existe al pedir la página.
  return (
    <Suspense fallback={<CargandoPanel />}>
      <PlantillaPanel>{children}</PlantillaPanel>
    </Suspense>
  );
}
