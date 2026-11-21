import type { Metadata } from "next";
import { Suspense } from "react";

import { PaginaClientes } from "@/components/panel/clientes/PaginaClientes";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";

export const metadata: Metadata = { title: "Clientes" };

export default function Clientes() {
  return (
    <RequiereCapacidad capacidad="clientes.ver">
      <Suspense>
        <PaginaClientes />
      </Suspense>
    </RequiereCapacidad>
  );
}
