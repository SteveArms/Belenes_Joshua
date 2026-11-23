"use client";

import Link from "next/link";

import { Button } from "@/components/ui/Button";
import { IconoChevronIzquierda, IconoCorreo, IconoPin, IconoTelefono } from "@/components/ui/Iconos";
import { ErrorApi } from "@/lib/api";
import { clientes as api } from "@/lib/api/panel";
import { formatearFecha, formatearPrecio } from "@/lib/formato";
import { formatearMesAnio, formatearTelefonoPeru, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { ClienteDetalle } from "@/types/panel";

import { BotonWhatsapp } from "../BotonWhatsapp";
import { EstadoBadge } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { Etiqueta } from "../Etiqueta";
import { BloqueDetalle, PanelDetalle, SeccionDetalle } from "../PanelDetalle";

const PEDIDOS_COLECCIONISTA = 3;

function direccion({ direccion_principal: d }: ClienteDetalle) {
  if (!d) return null;
  return [d.direccion, d.ciudad, d.departamento].filter(Boolean).join(", ");
}

export function DetalleCliente({ id, alVolver }: { id: number; alVolver: () => void }) {
  const { datos, error, recargar } = useConsulta(`cliente:${id}`, (signal) => api.obtenerCliente(id, { signal }));

  let contenido;
  if (error) {
    contenido =
      error instanceof ErrorApi && error.estadoHttp === 404 ? (
        <EstadoError mensaje="No encontramos este cliente. Puede que el enlace esté mal escrito." />
      ) : (
        <EstadoError mensaje={mensajeDeError(error, "No se pudo cargar el cliente.")} alReintentar={recargar} />
      );
  } else if (!datos) {
    contenido = (
      <div role="status" aria-label="Cargando el cliente" className="flex flex-col gap-6 rounded-lg bg-blanco p-6 shadow-tarjeta sm:p-8">
        {["h-10 w-2/3", "h-28", "h-14", "h-24", "h-40"].map((tamano, indice) => (
          <span key={indice} className={`block rounded-md bg-crema motion-safe:animate-pulse ${tamano}`} />
        ))}
      </div>
    );
  } else {
    contenido = <Detalle cliente={datos} />;
  }

  return (
    <div className="flex flex-col gap-4">
      <Button variante="outline" tamano="sm" onClick={alVolver} className="self-start 2xl:hidden">
        <IconoChevronIzquierda tamano={16} className="rtl:-scale-x-100" />
        Volver a clientes
      </Button>
      {contenido}
    </div>
  );
}

function Detalle({ cliente }: { cliente: ClienteDetalle }) {
  const ubicacion = direccion(cliente);
  return (
    <PanelDetalle
      variante="marino"
      etiqueta="Detalle del cliente"
      insignia={
        cliente.pedidos_entregados >= PEDIDOS_COLECCIONISTA && (
          <span
            title={`${cliente.pedidos_entregados} pedidos entregados`}
            className="rounded-full bg-olivo-oscuro px-3 py-1 text-xs font-semibold tracking-[0.12em] whitespace-nowrap text-olivo-suave uppercase"
          >
            Coleccionista
          </span>
        )
      }
      titulo={cliente.nombre}
      subtitulo={`Cliente desde ${formatearMesAnio(cliente.fecha_registro)}`}
      avatar={
        <span
          aria-hidden
          className="inline-flex size-14 shrink-0 items-center justify-center rounded-lg bg-dorado-suave font-serif text-2xl font-medium text-dorado-oscuro"
        >
          {cliente.iniciales}
        </span>
      }
    >
      <BloqueDetalle>
        <h3 className="sr-only">Contacto</h3>
        <ul className="flex flex-col gap-3 text-tinta">
          <li className="flex gap-3">
            <IconoCorreo tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
            <a href={`mailto:${cliente.email}`} className="min-w-0 [overflow-wrap:anywhere] underline-offset-4 hover:underline">
              {cliente.email}
            </a>
          </li>
          <li className="flex gap-3">
            <IconoTelefono tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
            {cliente.telefono ? (
              <span className="tabular-nums">{formatearTelefonoPeru(cliente.telefono)}</span>
            ) : (
              <span className="text-tinta">Sin teléfono</span>
            )}
          </li>
          <li className="flex gap-3">
            <IconoPin tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
            <span className="text-pretty">{ubicacion ?? "Sin dirección guardada"}</span>
          </li>
        </ul>
      </BloqueDetalle>

      {cliente.enlace_whatsapp && <BotonWhatsapp href={cliente.enlace_whatsapp} />}

      <div className="grid grid-cols-2 gap-4">
        <BloqueDetalle>
          <p className="text-xs font-semibold tracking-[0.12em] text-tinta uppercase">Total gastado</p>
          <p className="mt-2 font-serif text-3xl leading-tight font-medium text-dorado-oscuro tabular-nums">
            {formatearPrecio(cliente.total_gastado)}
          </p>
        </BloqueDetalle>
        <BloqueDetalle>
          <p className="text-xs font-semibold tracking-[0.12em] text-tinta uppercase">Pedidos realizados</p>
          <p className="mt-2 text-tinta">
            <span className="font-serif text-3xl font-medium text-marino-oscuro tabular-nums">{cliente.cantidad_pedidos}</span>{" "}
            {cliente.cantidad_pedidos === 1 ? "pedido" : "pedidos"}
          </p>
        </BloqueDetalle>
      </div>

      <SeccionDetalle titulo="Historial de pedidos" accion={<Etiqueta>Recientes</Etiqueta>}>
        {cliente.pedidos.length === 0 ? (
          <p className="rounded-md bg-crema p-5 text-tinta">Aún no tiene pedidos.</p>
        ) : (
          <ul className="flex flex-col gap-2.5">
            {cliente.pedidos.map((pedido) => (
              <li key={pedido.codigo}>
                <Link
                  href={`/panel/pedidos?pedido=${encodeURIComponent(pedido.codigo)}`}
                  className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 rounded-md bg-crema p-4 transition-colors duration-150 hover:bg-linea/60"
                >
                  <span className="flex flex-col gap-1">
                    <span className="font-semibold tracking-[0.12em] text-marino-oscuro">{pedido.codigo}</span>
                    <span className="text-sm text-tinta">{formatearFecha(pedido.fecha_creacion)}</span>
                  </span>
                  <EstadoBadge estado={pedido.estado} />
                  <span className="font-semibold tracking-wide text-dorado-oscuro tabular-nums">
                    {formatearPrecio(pedido.total)}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </SeccionDetalle>
    </PanelDetalle>
  );
}
