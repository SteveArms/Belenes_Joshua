import type { Metadata } from "next";

import { PaginaCheckout } from "@/components/checkout/PaginaCheckout";
import { obtenerConfiguracionTienda } from "@/lib/api/tienda";

export const metadata: Metadata = {
  title: "Finalizar pedido",
  robots: { index: false, follow: false },
};

export default async function Checkout() {
  const configuracion = await obtenerConfiguracionTienda();
  return <PaginaCheckout configuracion={configuracion.ok ? configuracion.datos : null} />;
}
