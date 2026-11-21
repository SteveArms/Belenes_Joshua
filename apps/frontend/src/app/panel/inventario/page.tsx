import type { Metadata } from "next";

import { EncabezadoPagina } from "@/components/panel/EncabezadoPagina";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";
import { SeccionEnConstruccion } from "@/components/panel/SeccionEnConstruccion";

export const metadata: Metadata = { title: "Inventario" };

export default function PaginaInventario() {
  return (
    <RequiereCapacidad capacidad="inventario.gestionar">
      <EncabezadoPagina etiqueta="Control de existencias" titulo="Inventario" />
      <SeccionEnConstruccion descripcion="Aquí podrás registrar entradas, ajustar el stock y cambiar los mínimos." />
    </RequiereCapacidad>
  );
}
