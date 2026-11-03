import Link from "next/link";

import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { IconoFlecha, IconoPaquete } from "@/components/ui/Iconos";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

// Pendiente: conectar con la API de facturación (Día 6).
export function SeccionPedidos() {
  return (
    <section aria-labelledby="titulo-pedidos" id="pedidos" className="scroll-mt-6">
      <EncabezadoSeccion id="titulo-pedidos" antetitulo="Archivo de creaciones" titulo="Mis pedidos" />
      <Card className="mt-5 flex flex-col items-center px-6 py-12 text-center">
        <span className="inline-flex size-14 items-center justify-center rounded-lg bg-crema text-dorado-oscuro">
          <IconoPaquete tamano={28} />
        </span>
        <p className="mt-4 font-serif text-xl font-bold text-marino-oscuro">Aún no tienes pedidos</p>
        <p className="mt-2 max-w-sm text-sm text-pretty text-tinta">
          Aquí verás el estado de cada encargo, desde el taller hasta tu puerta.
        </p>
        <Link href="/catalogo" className={clasesBoton({ className: "mt-6" })}>
          Ver catálogo
          <IconoFlecha tamano={18} />
        </Link>
      </Card>
    </section>
  );
}
