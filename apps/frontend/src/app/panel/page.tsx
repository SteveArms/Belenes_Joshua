import type { Metadata } from "next";

import { ResumenInicio } from "@/components/panel/inicio/ResumenInicio";

// La plantilla de título del layout no aplica a la página de su mismo segmento.
export const metadata: Metadata = { title: { absolute: "Inicio · Panel | Belenes Joshua" } };

export default function InicioPanel() {
  return <ResumenInicio />;
}
