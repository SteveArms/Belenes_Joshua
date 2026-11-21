import type { Metadata } from "next";

import { EncabezadoPagina } from "@/components/panel/EncabezadoPagina";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";
import { SeccionEnConstruccion } from "@/components/panel/SeccionEnConstruccion";

export const metadata: Metadata = { title: "Pedidos" };

export default function PaginaPedidos() {
  return (
    <RequiereCapacidad capacidad="pedidos.gestionar">
      <EncabezadoPagina etiqueta="Registro de campaña" titulo="Pedidos" />
      <SeccionEnConstruccion descripcion="Aquí podrás buscar pedidos, ver su detalle y cambiar su estado." />
    </RequiereCapacidad>
  );
}
