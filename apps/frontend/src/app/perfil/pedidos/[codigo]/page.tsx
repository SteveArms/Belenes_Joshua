import type { Metadata } from "next";

import { DetalleMiPedido } from "@/components/perfil/DetalleMiPedido";
import { obtenerConfiguracionTienda } from "@/lib/api/tienda";

// Ruta protegida por src/proxy.ts; el pedido se pide con la sesión del navegador.
export const metadata: Metadata = {
  title: "Detalle del pedido",
  robots: { index: false, follow: false },
};

interface PropsPagina {
  params: Promise<{ codigo: string }>;
}

export default async function PaginaMiPedido({ params }: PropsPagina) {
  const [{ codigo }, configuracion] = await Promise.all([params, obtenerConfiguracionTienda()]);
  return (
    <DetalleMiPedido
      codigo={codigo}
      configuracion={configuracion.ok ? configuracion.datos : null}
    />
  );
}
