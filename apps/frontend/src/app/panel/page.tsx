import type { Metadata } from "next";

import { EncabezadoPagina } from "@/components/panel/EncabezadoPagina";
import { SeccionEnConstruccion } from "@/components/panel/SeccionEnConstruccion";

export const metadata: Metadata = { title: "Inicio" };

export default function InicioPanel() {
  return (
    <>
      <EncabezadoPagina etiqueta="Resumen de taller & tienda" titulo="Panorama general" />
      <SeccionEnConstruccion descripcion="Aquí verás los pedidos pendientes, las ventas y los productos con stock bajo." />
    </>
  );
}
