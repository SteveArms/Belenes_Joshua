import type { Metadata } from "next";
import { Suspense } from "react";

import { PaginaMensajes } from "@/components/panel/mensajes/PaginaMensajes";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Mensajes" };

export default function Mensajes() {
  return (
    <RequiereCapacidad capacidad="contacto.gestionar">
      <Suspense>
        <PaginaMensajes />
      </Suspense>
    </RequiereCapacidad>
  );
}
