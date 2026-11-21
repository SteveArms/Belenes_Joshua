import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { DetallePedido } from "@/components/pedido/DetallePedido";
import { obtenerPedidoPorToken } from "@/lib/api/facturacion";
import { obtenerConfiguracionTienda } from "@/lib/api/tienda";

export const metadata: Metadata = {
  title: "Tu pedido",
  robots: { index: false, follow: false },
};

interface PropsPagina {
  params: Promise<{ codigo: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}

export default async function PaginaPedido({ params, searchParams }: PropsPagina) {
  const { codigo } = await params;
  const { t } = await searchParams;
  if (typeof t !== "string" || !t) notFound();

  const [pedido, configuracion] = await Promise.all([
    obtenerPedidoPorToken(codigo, t),
    obtenerConfiguracionTienda(),
  ]);
  if (!pedido) notFound();

  return (
    <DetallePedido
      pedido={pedido}
      configuracion={configuracion.ok ? configuracion.datos : null}
      abrirWhatsapp
    />
  );
}
