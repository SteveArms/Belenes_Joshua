"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { DetallePedido } from "@/components/pedido/DetallePedido";
import { EsqueletoPedido } from "@/components/pedido/EsqueletoPedido";
import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { ErrorApi, facturacion } from "@/lib/api";
import type { ConfiguracionTienda, Pedido } from "@/types/facturacion";

type Estado =
  | { tipo: "cargando" }
  | { tipo: "no_encontrado" }
  | { tipo: "error" }
  | { tipo: "listo"; pedido: Pedido };

export function DetalleMiPedido({
  codigo,
  configuracion,
}: {
  codigo: string;
  configuracion: ConfiguracionTienda | null;
}) {
  const [estado, setEstado] = useState<Estado>({ tipo: "cargando" });

  useEffect(() => {
    const control = new AbortController();
    facturacion
      .obtenerMiPedido(codigo, { signal: control.signal })
      .then((pedido) => setEstado({ tipo: "listo", pedido }))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return;
        const noExiste = error instanceof ErrorApi && error.estadoHttp === 404;
        setEstado({ tipo: noExiste ? "no_encontrado" : "error" });
      });
    return () => control.abort();
  }, [codigo]);

  if (estado.tipo === "cargando") return <EsqueletoPedido />;
  if (estado.tipo === "listo") {
    return <DetallePedido pedido={estado.pedido} configuracion={configuracion} />;
  }

  return (
    <Container className="py-16">
      <Card className="mx-auto flex max-w-xl flex-col items-center px-6 py-12 text-center">
        <h1 className="font-serif text-2xl font-bold text-balance text-marino-oscuro">
          {estado.tipo === "no_encontrado"
            ? "No encontramos ese pedido en tu cuenta"
            : "No se pudo cargar el pedido"}
        </h1>
        <p className="mt-3 text-pretty text-tinta">
          {estado.tipo === "no_encontrado"
            ? "Revisa el código o vuelve a la lista de tus pedidos."
            : "Revisa tu conexión e inténtalo de nuevo en unos minutos."}
        </p>
        <Link href="/perfil#pedidos" className={clasesBoton({ className: "mt-8" })}>
          Ver mis pedidos
        </Link>
      </Card>
    </Container>
  );
}
