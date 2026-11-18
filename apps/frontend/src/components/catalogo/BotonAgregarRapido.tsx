"use client";

import { useState } from "react";

import { useCarrito } from "@/components/carrito/CarritoProvider";
import { Button } from "@/components/ui/Button";
import { IconoBolsa, IconoCargando } from "@/components/ui/Iconos";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";

interface PropsBotonAgregarRapido {
  varianteId: number;
  nombre: string;
  className?: string;
}

/** Agrega una unidad desde la tarjeta, para productos con un solo tamaño. */
export function BotonAgregarRapido({ varianteId, nombre, className }: PropsBotonAgregarRapido) {
  const { agregar } = useCarrito();
  const toast = useToast();
  const [enviando, setEnviando] = useState(false);

  async function agregarUno() {
    if (enviando) return;
    setEnviando(true);
    try {
      await agregar(varianteId, 1);
      toast.exito(`${nombre}: agregado al carrito`, {
        accion: { etiqueta: "Ver carrito", href: "/carrito" },
      });
    } catch (motivo) {
      toast.error(
        motivo instanceof ErrorApi
          ? motivo.detalle
          : "No se pudo agregar al carrito. Revisa tu conexión e inténtalo de nuevo.",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Button aria-disabled={enviando || undefined} onClick={agregarUno} className={className}>
      {enviando ? <IconoCargando tamano={18} /> : <IconoBolsa tamano={18} />}
      <span>
        {enviando ? (
          "Agregando…"
        ) : (
          <>
            Agregar<span className="@max-3xs:sr-only"> al carrito</span>
          </>
        )}
      </span>
      <span className="sr-only">: {nombre}</span>
    </Button>
  );
}
