import type { Metadata } from "next";
import { Suspense } from "react";

import { EditorProducto } from "@/components/panel/productos/EditorProducto";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Nuevo producto" };

export default function NuevoProducto() {
  return (
    <RequiereCapacidad capacidad="catalogo.gestionar">
      <Suspense>
        <EditorProducto />
      </Suspense>
    </RequiereCapacidad>
  );
}
