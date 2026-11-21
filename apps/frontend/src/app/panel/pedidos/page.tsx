import type { Metadata } from "next";
import { Suspense } from "react";

import { PaginaPedidos } from "@/components/panel/pedidos/PaginaPedidos";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Pedidos" };

export default function Pedidos() {
  return (
    <RequiereCapacidad capacidad="pedidos.gestionar">
      <Suspense>
        <PaginaPedidos />
      </Suspense>
    </RequiereCapacidad>
  );
}
