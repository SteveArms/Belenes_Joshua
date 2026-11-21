import type { Metadata } from "next";
import { Suspense } from "react";

import { EditorProducto } from "@/components/panel/productos/EditorProducto";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Producto" };

export default function EditarProducto() {
  return (
    <RequiereCapacidad capacidad="catalogo.ver">
      <Suspense>
        <EditorProducto />
      </Suspense>
    </RequiereCapacidad>
  );
}
