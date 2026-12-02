import type { ReactNode } from "react";

import type { EstadoMensaje, EstadoPedido } from "@/types/panel";

export type TonoInsignia = "exito" | "aviso" | "peligro" | "neutro" | "info";

const TONOS: Record<TonoInsignia, string> = {
  exito: "bg-olivo-suave text-olivo-oscuro",
  aviso: "bg-dorado-suave text-dorado-oscuro",
  peligro: "bg-peligro-suave text-peligro",
  neutro: "bg-linea text-tinta",
  info: "bg-linea text-marino-oscuro",
};

interface PropsInsignia {
  tono: TonoInsignia;
  /** Punto delante del texto, como en "• Por atender". */
  punto?: boolean;
  icono?: ReactNode;
  children: ReactNode;
  /** Deja que un texto largo se parta en varias líneas. */
  multilinea?: boolean;
}

/** Píldora de estado en mayúsculas. El texto siempre acompaña al color. */
export function Insignia({ tono, punto = false, icono, children, multilinea = false }: PropsInsignia) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold tracking-[0.1em] uppercase ${
        multilinea ? "rounded-xl leading-snug text-pretty" : "rounded-full leading-none whitespace-nowrap"
      } ${TONOS[tono]}`}
    >
      {punto && <span aria-hidden className="size-1.5 shrink-0 rounded-full bg-current" />}
      {icono}
      {children}
    </span>
  );
}

const ESTADOS: Record<EstadoPedido, { texto: string; tono: TonoInsignia }> = {
  pendiente: { texto: "Pendiente", tono: "aviso" },
  confirmado: { texto: "Confirmado", tono: "info" },
  pagado: { texto: "Pagado", tono: "exito" },
  listo_para_recojo: { texto: "Listo para recojo", tono: "info" },
  enviado: { texto: "Enviado", tono: "info" },
  entregado: { texto: "Entregado", tono: "exito" },
  cancelado: { texto: "Cancelado", tono: "peligro" },
  vencido: { texto: "Vencido", tono: "neutro" },
};

export function textoEstado(estado: EstadoPedido) {
  return ESTADOS[estado].texto;
}

/** Estado de un pedido. */
export function EstadoBadge({ estado }: { estado: EstadoPedido }) {
  const { texto, tono } = ESTADOS[estado];
  return <Insignia tono={tono}>{texto}</Insignia>;
}

const ESTADOS_MENSAJE: Record<EstadoMensaje, { texto: string; tono: TonoInsignia }> = {
  nuevo: { texto: "Nuevo", tono: "aviso" },
  en_atencion: { texto: "En atención", tono: "info" },
  respondido: { texto: "Respondido", tono: "exito" },
  archivado: { texto: "Archivado", tono: "neutro" },
};

export function textoEstadoMensaje(estado: EstadoMensaje) {
  return ESTADOS_MENSAJE[estado].texto;
}

/** Estado de un mensaje de contacto. */
export function EstadoMensajeBadge({ estado }: { estado: EstadoMensaje }) {
  const { texto, tono } = ESTADOS_MENSAJE[estado];
  return (
    <Insignia tono={tono} punto={estado === "nuevo"}>
      {texto}
    </Insignia>
  );
}
