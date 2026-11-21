import type { Metadata } from "next";

import { EncabezadoPagina } from "@/components/panel/EncabezadoPagina";
import { RequiereCapacidad } from "@/components/panel/RequiereCapacidad";
import { SeccionEnConstruccion } from "@/components/panel/SeccionEnConstruccion";

export const metadata: Metadata = { title: "Productos" };

export default function PaginaProductos() {
  return (
    <RequiereCapacidad capacidad="catalogo.gestionar">
      <EncabezadoPagina etiqueta="Catálogo artesanal" titulo="Productos" />
      <SeccionEnConstruccion descripcion="Aquí podrás crear y editar productos, sus tamaños e imágenes." />
    </RequiereCapacidad>
  );
}
