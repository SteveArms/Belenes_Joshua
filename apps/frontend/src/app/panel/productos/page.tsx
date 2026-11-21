import type { Metadata } from "next";
import { Suspense } from "react";

import { PaginaProductos } from "@/components/panel/productos/PaginaProductos";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Productos" };

export default function Productos() {
  return (
    <RequiereCapacidad capacidad="catalogo.ver">
      <Suspense>
        <PaginaProductos />
      </Suspense>
    </RequiereCapacidad>
  );
}
