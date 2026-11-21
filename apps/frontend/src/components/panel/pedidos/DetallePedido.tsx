"use client";

import { IconoChevronIzquierda, IconoEmblema, IconoPin } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { Button } from "@/components/ui/Button";
import { ErrorApi } from "@/lib/api";
import { pedidos as api } from "@/lib/api/panel";
import { formatearFecha, formatearPrecio } from "@/lib/formato";
import { formatearTelefono, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { PedidoPanel } from "@/types/panel";

import { BotonWhatsapp } from "../BotonWhatsapp";
import { EstadoBadge } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { BloqueDetalle, PanelDetalle, SeccionDetalle } from "../PanelDetalle";
import { CambiarEstado } from "./CambiarEstado";

interface PropsDetallePedido {
  codigo: string;
  alVolver: () => void;
  /** Avisa a la lista para que refresque estados y contadores. */
  alCambiarEstado: () => void;
}

export function DetallePedido({ codigo, alVolver, alCambiarEstado }: PropsDetallePedido) {
  const { datos, error, recargar, reemplazar } = useConsulta(`pedido:${codigo}`, (signal) =>
    api.obtenerPedido(codigo, { signal }),
  );

  const volver = (
    <Button variante="outline" tamano="sm" onClick={alVolver} className="self-start xl:hidden">
      <IconoChevronIzquierda tamano={16} className="rtl:-scale-x-100" />
      Volver a pedidos
    </Button>
  );

  let contenido;
  if (error) {
    contenido =
      error instanceof ErrorApi && error.estadoHttp === 404 ? (
        <EstadoError mensaje={`No encontramos el pedido ${codigo}. Puede que el enlace esté mal escrito.`} />
      ) : (
        <EstadoError mensaje={mensajeDeError(error, "No se pudo cargar el pedido.")} alReintentar={recargar} />
      );
  } else if (!datos) {
    contenido = <EsqueletoDetalle />;
  } else {
    contenido = (
      <Detalle
        pedido={datos}
        alCambiar={(pedido) => {
          reemplazar(pedido);
          alCambiarEstado();
        }}
      />
    );
  }

  return (
    <div className="flex flex-col gap-4">
      {volver}
      {contenido}
    </div>
  );
}

function Detalle({ pedido, alCambiar }: { pedido: PedidoPanel; alCambiar: (pedido: PedidoPanel) => void }) {
  return (
    <PanelDetalle
      etiqueta="Selección activa"
      insignia={<EstadoBadge estado={pedido.estado} />}
      titulo={`Detalle del pedido ${pedido.codigo}`}
      subtitulo={`Registrado el ${formatearFecha(pedido.fecha_creacion)} · ${pedido.metodo_entrega_nombre}`}
    >
      <BloqueDetalle>
        <h3 className="text-xs font-semibold tracking-[0.15em] text-marino-oscuro uppercase">
          Datos del cliente
        </h3>
        <div className="mt-3 flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
          <p className="text-xl font-medium text-marino-oscuro">{pedido.nombre_completo}</p>
          <a
            href={`tel:+51${pedido.telefono}`}
            className="text-marino-oscuro tabular-nums underline-offset-4 hover:underline"
          >
            {formatearTelefono(pedido.telefono)}
          </a>
        </div>
        <p className="mt-3 flex gap-3 text-pretty text-tinta">
          <IconoPin tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
          {pedido.entrega}
          {pedido.referencia && ` (${pedido.referencia})`}
        </p>
        {pedido.email && <p className="mt-2 text-sm [overflow-wrap:anywhere] text-tinta">{pedido.email}</p>}
        {pedido.notas && <p className="mt-2 text-sm text-pretty text-tinta">Notas: {pedido.notas}</p>}
      </BloqueDetalle>

      <SeccionDetalle titulo="Piezas del nacimiento">
        <ul className="flex flex-col gap-2.5">
          {pedido.lineas.map((linea) => (
            <li key={linea.variante_id} className="flex items-center gap-4 rounded-md bg-crema p-2.5 pe-4">
              <div className="relative size-16 shrink-0 overflow-hidden rounded-sm bg-blanco">
                {linea.imagen_url ? (
                  <ImagenCloudinary
                    src={linea.imagen_url}
                    alt=""
                    fill
                    sizes="4rem"
                    className="object-cover outline -outline-offset-1 outline-black/10"
                  />
                ) : (
                  <span className="flex size-full items-center justify-center text-dorado">
                    <IconoEmblema tamano={24} />
                  </span>
                )}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-lg text-tinta" title={linea.nombre_producto}>
                  {linea.nombre_producto}
                </p>
                <p className="text-sm text-tinta">
                  Tamaño: {linea.tamano} · Cant: {linea.cantidad}
                </p>
              </div>
              <p className="shrink-0 font-semibold tracking-wide text-dorado-oscuro tabular-nums">
                {formatearPrecio(linea.subtotal)}
              </p>
            </li>
          ))}
        </ul>
      </SeccionDetalle>

      <BloqueDetalle>
        <dl className="flex flex-col gap-2 text-tinta tabular-nums">
          <div className="flex justify-between gap-4">
            <dt>Subtotal</dt>
            <dd>{formatearPrecio(pedido.subtotal)}</dd>
          </div>
          <div className="flex justify-between gap-4">
            <dt>Envío</dt>
            <dd>{Number(pedido.costo_envio) === 0 ? "Gratis" : formatearPrecio(pedido.costo_envio)}</dd>
          </div>
          <div className="mt-4 flex items-baseline justify-between gap-4">
            <dt className="text-xl font-semibold text-marino-oscuro">Total</dt>
            <dd className="font-serif text-3xl font-medium text-dorado-oscuro">{formatearPrecio(pedido.total)}</dd>
          </div>
        </dl>
      </BloqueDetalle>

      {pedido.motivo_cancelacion && (
        <BloqueDetalle className="bg-peligro-suave">
          <p className="text-sm text-peligro">
            <span className="font-semibold">Motivo de la cancelación:</span> {pedido.motivo_cancelacion}
          </p>
        </BloqueDetalle>
      )}

      <CambiarEstado pedido={pedido} alCambiar={alCambiar} />

      <BotonWhatsapp href={pedido.enlace_whatsapp} />
    </PanelDetalle>
  );
}

function EsqueletoDetalle() {
  return (
    <div
      role="status"
      aria-label="Cargando el pedido"
      className="flex flex-col gap-6 rounded-lg bg-blanco p-6 shadow-tarjeta xl:p-9"
    >
      {["h-8 w-2/3", "h-28", "h-20", "h-20", "h-24"].map((tamano, indice) => (
        <span key={indice} className={`block rounded-md bg-crema motion-safe:animate-pulse ${tamano}`} />
      ))}
    </div>
  );
}
