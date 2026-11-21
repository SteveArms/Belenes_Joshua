import type { Metadata } from "next";
import { Suspense } from "react";

import { PaginaInventario } from "@/components/panel/inventario/PaginaInventario";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Inventario" };

export default function Inventario() {
  return (
    <RequiereCapacidad capacidad="inventario.ver">
      <Suspense>
        <PaginaInventario />
      </Suspense>
    </RequiereCapacidad>
  );
}
