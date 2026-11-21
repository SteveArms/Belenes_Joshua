import type { ReactNode } from "react";

import { PlantillaTienda } from "@/components/layout/PlantillaTienda";

export default function LayoutTienda({ children }: { children: ReactNode }) {
  return <PlantillaTienda>{children}</PlantillaTienda>;
}
