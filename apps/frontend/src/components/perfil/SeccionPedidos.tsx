"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { EstadoPedido } from "@/components/pedido/EstadoPedido";
import { Button, clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { IconoChevronDerecha, IconoFlecha, IconoPaquete, IconoWhatsapp } from "@/components/ui/Iconos";
import { facturacion } from "@/lib/api";
import { formatearFecha, formatearPrecio } from "@/lib/formato";
import type { PaginaPedidos } from "@/types/facturacion";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

type Estado = { tipo: "cargando" } | { tipo: "error" } | { tipo: "listo"; pagina: PaginaPedidos };

export function SeccionPedidos() {
  const [estado, setEstado] = useState<Estado>({ tipo: "cargando" });

  const cargar = useCallback((signal?: AbortSignal) => {
    return facturacion
      .listarMisPedidos({ signal })
      .then((pagina) => setEstado({ tipo: "listo", pagina }))
      .catch((error: unknown) => {
        if (!(error instanceof DOMException && error.name === "AbortError")) {
          setEstado({ tipo: "error" });
        }
      });
  }, []);

  useEffect(() => {
    const control = new AbortController();
    cargar(control.signal);
    return () => control.abort();
  }, [cargar]);

  function reintentar() {
    setEstado({ tipo: "cargando" });
    cargar();
  }

  return (
    <section aria-labelledby="titulo-pedidos" id="pedidos" className="scroll-mt-6">
      <EncabezadoSeccion id="titulo-pedidos" antetitulo="Archivo de creaciones" titulo="Mis pedidos" />
      {estado.tipo === "cargando" ? (
        <Card className="mt-5" aria-busy>
          <div role="status" aria-label="Cargando tus pedidos" className="flex flex-col gap-4">
            {[0, 1, 2].map((fila) => (
              <div key={fila} className="h-14 rounded-sm bg-linea motion-safe:animate-pulse" />
            ))}
          </div>
        </Card>
      ) : estado.tipo === "error" ? (
        <Card className="mt-5 flex flex-col items-center px-6 py-10 text-center">
          <p className="font-serif text-xl font-bold text-marino-oscuro">
            No se pudieron cargar tus pedidos
          </p>
          <p className="mt-2 text-sm text-pretty text-tinta">Revisa tu conexión e inténtalo de nuevo.</p>
          <Button className="mt-6" onClick={reintentar}>
            Reintentar
          </Button>
        </Card>
      ) : estado.pagina.results.length === 0 ? (
        <SinPedidos />
      ) : (
        <ListaPedidos pagina={estado.pagina} />
      )}
    </section>
  );
}

function ListaPedidos({ pagina }: { pagina: PaginaPedidos }) {
  return (
    <Card relleno={false} className="mt-5">
      <ul className="divide-y divide-linea">
        {pagina.results.map((pedido) => (
          <li key={pedido.codigo} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:gap-4 sm:px-6">
            <Link
              href={`/perfil/pedidos/${encodeURIComponent(pedido.codigo)}`}
              className="group flex min-w-0 flex-1 items-center gap-4 rounded-sm"
            >
              <span className="flex min-w-0 flex-1 flex-col gap-1">
                <span className="flex flex-wrap items-center gap-x-3 gap-y-1">
                  <span className="font-serif text-lg font-bold text-marino-oscuro tabular-nums underline-offset-4 group-hover:underline">
                    {pedido.codigo}
                  </span>
                  <EstadoPedido estado={pedido.estado} />
                </span>
                <span className="text-sm text-tinta">
                  {formatearFecha(pedido.fecha_creacion)} · {pedido.metodo_entrega_nombre}
                </span>
              </span>
              <span className="font-serif text-lg font-bold whitespace-nowrap text-dorado-oscuro tabular-nums">
                {formatearPrecio(pedido.total)}
              </span>
              <IconoChevronDerecha tamano={18} className="shrink-0 text-tinta rtl:rotate-180" />
              <span className="sr-only">Ver el detalle del pedido {pedido.codigo}</span>
            </Link>
            {pedido.estado === "pendiente" && pedido.enlace_whatsapp ? (
              <a
                href={pedido.enlace_whatsapp}
                target="_blank"
                rel="noopener noreferrer"
                className={clasesBoton({ tamano: "sm", variante: "outline", className: "self-start sm:self-auto" })}
              >
                <IconoWhatsapp tamano={16} className="shrink-0" />
                Enviar por WhatsApp
                <span className="sr-only"> el pedido {pedido.codigo} (se abre en otra pestaña)</span>
              </a>
            ) : null}
          </li>
        ))}
      </ul>
      {pagina.count > pagina.results.length ? (
        <p className="border-t border-linea px-6 py-3 text-sm text-tinta">
          Se muestran tus {pagina.results.length} pedidos más recientes de {pagina.count}.
        </p>
      ) : null}
    </Card>
  );
}

function SinPedidos() {
  return (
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
  );
}
