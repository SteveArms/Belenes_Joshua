import type { Metadata } from "next";
import type { ReactNode } from "react";

import { PlantillaPanel } from "@/components/panel/PlantillaPanel";

export const metadata: Metadata = {
  title: { default: "Panel de administración", template: "%s · Panel | Belenes Joshua" },
  // Ninguna página del panel se indexa ni se guarda en caché de buscadores.
  robots: { index: false, follow: false, nocache: true, googleBot: { index: false, follow: false } },
};

export default function LayoutPanel({ children }: { children: ReactNode }) {
  return <PlantillaPanel>{children}</PlantillaPanel>;
}
