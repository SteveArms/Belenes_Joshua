import type { Metadata } from "next";

import { EncabezadoPagina } from "@/components/panel/EncabezadoPagina";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";
import { SeccionEnConstruccion } from "@/components/panel/SeccionEnConstruccion";

export const metadata: Metadata = { title: "Clientes" };

export default function PaginaClientes() {
  return (
    <RequiereCapacidad capacidad="clientes.ver">
      <EncabezadoPagina etiqueta="Directorio de coleccionistas" titulo="Clientes" />
      <SeccionEnConstruccion descripcion="Aquí podrás consultar los clientes registrados y su historial de pedidos." />
    </RequiereCapacidad>
  );
}
