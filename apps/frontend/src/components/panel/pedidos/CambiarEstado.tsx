"use client";

import { useId, useState } from "react";

import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { pedidos as api } from "@/lib/api/panel";
import { mensajeDeError } from "@/lib/panel/formato";
import type { PedidoPanel, TransicionPermitida } from "@/types/panel";

import { EstadoBadge, textoEstado } from "../EstadoBadge";
import { ModalConfirmacion } from "../ModalConfirmacion";
import { SeccionDetalle } from "../PanelDetalle";

const CONSECUENCIAS: Partial<Record<TransicionPermitida["estado"], string>> = {
  confirmado: "El stock reservado se descuenta del inventario.",
  cancelado: "Las unidades vuelven al stock. No se puede deshacer.",
};

function consecuencia(pedido: PedidoPanel, transicion: TransicionPermitida) {
  if (transicion.estado === "cancelado" && pedido.estado === "pendiente") {
    return "La reserva de stock se libera. No se puede deshacer.";
  }
  return CONSECUENCIAS[transicion.estado] ?? "No se puede volver al estado anterior.";
}

interface PropsCambiarEstado {
  pedido: PedidoPanel;
  alCambiar: (pedido: PedidoPanel) => void;
}

/** Solo muestra las transiciones que permite la API; cada una se confirma en un modal. */
export function CambiarEstado({ pedido, alCambiar }: PropsCambiarEstado) {
  const toast = useToast();
  const id = useId();
  const [elegida, setElegida] = useState<TransicionPermitida | null>(null);
  const [motivo, setMotivo] = useState("");
  const [errorMotivo, setErrorMotivo] = useState<string | null>(null);
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  function abrir(transicion: TransicionPermitida) {
    setElegida(transicion);
    setMotivo("");
    setErrorMotivo(null);
    setErrorGeneral(null);
  }

  async function confirmar() {
    if (!elegida) return;
    const texto = motivo.trim();
    if (elegida.requiere_motivo && !texto) {
      setErrorMotivo("Escribe el motivo de la cancelación.");
      document.getElementById(`${id}-motivo`)?.focus();
      return;
    }
    setEnviando(true);
    setErrorGeneral(null);
    try {
      const actualizado = await api.cambiarEstado(pedido.codigo, {
        estado: elegida.estado,
        motivo: texto || undefined,
      });
      setElegida(null);
      alCambiar(actualizado);
      toast.exito(`Pedido ${pedido.codigo}: ${textoEstado(actualizado.estado).toLowerCase()}.`);
    } catch (error) {
      if (error instanceof ErrorApi && error.codigo === "motivo_obligatorio") {
        setErrorMotivo(error.detalle);
      } else {
        setErrorGeneral(mensajeDeError(error, "No se pudo cambiar el estado. Inténtalo de nuevo."));
      }
    } finally {
      setEnviando(false);
    }
  }

  const cancelar = elegida?.estado === "cancelado";

  return (
    <SeccionDetalle titulo="Actualizar estado">
      <p className="flex items-center gap-3 text-sm text-tinta">
        Estado actual <EstadoBadge estado={pedido.estado} />
      </p>
      {pedido.transiciones_permitidas.length === 0 ? (
        <p className="mt-3 text-sm text-pretty text-tinta">
          Este pedido ya no admite cambios de estado.
        </p>
      ) : (
        <div className="mt-3 grid grid-cols-2 gap-2">
          {pedido.transiciones_permitidas.map((transicion) => (
            <button
              key={transicion.estado}
              type="button"
              onClick={() => abrir(transicion)}
              className={`inline-flex min-h-10 items-center justify-center rounded-sm px-3 text-xs font-semibold tracking-[0.12em] uppercase transition-colors duration-150 last:odd:col-span-2 ${
                transicion.estado === "cancelado"
                  ? "bg-peligro-suave text-peligro hover:bg-peligro-suave/70"
                  : "bg-crema text-marino-oscuro hover:bg-linea"
              }`}
            >
              {transicion.nombre}
            </button>
          ))}
        </div>
      )}

      <ModalConfirmacion
        abierto={elegida !== null}
        alCerrar={() => setElegida(null)}
        alConfirmar={confirmar}
        titulo={
          cancelar
            ? `¿Cancelar el pedido ${pedido.codigo}?`
            : `¿Marcar el pedido ${pedido.codigo} como ${elegida ? textoEstado(elegida.estado).toLowerCase() : ""}?`
        }
        descripcion={elegida ? consecuencia(pedido, elegida) : undefined}
        textoConfirmar={cancelar ? "Cancelar pedido" : `Marcar como ${elegida ? textoEstado(elegida.estado).toLowerCase() : ""}`}
        destructiva={cancelar}
        procesando={enviando}
      >
        {cancelar && (
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${id}-motivo`} className="text-sm font-medium text-marino-oscuro">
              Motivo de la cancelación{elegida?.requiere_motivo ? "" : " (opcional)"}
            </label>
            <textarea
              id={`${id}-motivo`}
              data-autofocus
              rows={3}
              maxLength={255}
              value={motivo}
              onChange={(evento) => setMotivo(evento.target.value)}
              placeholder="El cliente desistió de la compra"
              aria-invalid={errorMotivo ? true : undefined}
              aria-describedby={errorMotivo ? `${id}-error` : `${id}-ayuda`}
              className="w-full rounded-sm border border-tinta-suave px-3.5 py-2.5 text-base text-tinta placeholder:text-tinta-suave aria-invalid:border-peligro sm:text-sm"
            />
            {errorMotivo ? (
              <p id={`${id}-error`} className="text-sm text-peligro">
                {errorMotivo}
              </p>
            ) : (
              <p id={`${id}-ayuda`} className="text-sm text-tinta">
                Queda guardado en el historial del pedido.
              </p>
            )}
          </div>
        )}
        {errorGeneral && (
          <p role="alert" className="rounded-sm bg-peligro-suave px-4 py-3 text-sm text-peligro">
            {errorGeneral}
          </p>
        )}
      </ModalConfirmacion>
    </SeccionDetalle>
  );
}
