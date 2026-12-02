"use client";

import { useEffect, useEffectEvent, useRef, useState, type FormEvent } from "react";

import { Button, clasesBoton } from "@/components/ui/Button";
import { IconoChevronIzquierda, IconoCorreo, IconoTelefono } from "@/components/ui/Iconos";
import { Select } from "@/components/ui/Select";
import { Textarea } from "@/components/ui/Textarea";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { contacto as api } from "@/lib/api/panel";
import { formatearFechaHora } from "@/lib/formato";
import { enlaceRespuestaCorreo } from "@/lib/panel/contacto";
import { formatearTelefonoPeru, mensajeDeError } from "@/lib/panel/formato";
import { refrescarMensajesNuevos } from "@/lib/panel/mensajesNuevos";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { EstadoMensaje, MensajeDetalle } from "@/types/panel";

import { BotonWhatsapp } from "../BotonWhatsapp";
import { EstadoMensajeBadge, textoEstadoMensaje } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { BloqueDetalle, PanelDetalle, SeccionDetalle } from "../PanelDetalle";

const ESTADOS: EstadoMensaje[] = ["nuevo", "en_atencion", "respondido", "archivado"];
const MAX_NOTA = 2000;

interface PropsDetalleMensaje {
  id: number;
  alVolver: () => void;
  /** Para refrescar la lista cuando cambia el estado. */
  alCambiar: () => void;
}

export function DetalleMensaje({ id, alVolver, alCambiar }: PropsDetalleMensaje) {
  const { datos, error, recargar, reemplazar } = useConsulta(`mensaje:${id}`, (signal) =>
    api.obtenerMensaje(id, { signal }),
  );
  const abierto = useRef(false);

  function alGuardar(actualizado: MensajeDetalle) {
    reemplazar(actualizado);
    alCambiar();
    void refrescarMensajesNuevos();
  }
  const alAbrir = useEffectEvent(alGuardar);

  // Abrir un mensaje nuevo lo pasa a "en atención"; el backend lo hace una sola vez.
  useEffect(() => {
    if (datos?.estado !== "nuevo" || abierto.current) return;
    abierto.current = true;
    api.abrirMensaje(id).then(
      (actualizado) => alAbrir(actualizado),
      () => {
        abierto.current = false;
      },
    );
  }, [datos?.estado, id]);

  let contenido;
  if (error) {
    contenido =
      error instanceof ErrorApi && error.estadoHttp === 404 ? (
        <EstadoError mensaje="No encontramos este mensaje. Puede que el enlace esté mal escrito." />
      ) : (
        <EstadoError mensaje={mensajeDeError(error, "No se pudo cargar el mensaje.")} alReintentar={recargar} />
      );
  } else if (!datos) {
    contenido = (
      <div role="status" aria-label="Cargando el mensaje" className="flex flex-col gap-6 rounded-lg bg-blanco p-6 shadow-tarjeta sm:p-8">
        {["h-10 w-2/3", "h-20", "h-40", "h-14", "h-32"].map((tamano, indice) => (
          <span key={indice} className={`block rounded-md bg-crema motion-safe:animate-pulse ${tamano}`} />
        ))}
      </div>
    );
  } else {
    contenido = <Detalle mensaje={datos} alGuardar={alGuardar} />;
  }

  return (
    <div className="flex flex-col gap-4">
      <Button variante="outline" tamano="sm" onClick={alVolver} className="self-start 2xl:hidden">
        <IconoChevronIzquierda tamano={16} className="rtl:-scale-x-100" />
        Volver a mensajes
      </Button>
      {contenido}
    </div>
  );
}

function Detalle({ mensaje, alGuardar }: { mensaje: MensajeDetalle; alGuardar: (m: MensajeDetalle) => void }) {
  return (
    <PanelDetalle
      etiqueta={mensaje.asunto_nombre}
      insignia={<EstadoMensajeBadge estado={mensaje.estado} />}
      titulo={mensaje.nombre}
      subtitulo={`Recibido el ${formatearFechaHora(mensaje.fecha_creacion)}`}
    >
      <BloqueDetalle>
        <h3 className="sr-only">Contacto</h3>
        <ul className="flex flex-col gap-3 text-tinta">
          <li className="flex gap-3">
            <IconoCorreo tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
            <span className="min-w-0 [overflow-wrap:anywhere]">{mensaje.email}</span>
          </li>
          <li className="flex gap-3">
            <IconoTelefono tamano={20} className="mt-0.5 shrink-0 text-dorado-oscuro" />
            {mensaje.telefono ? (
              <span className="tabular-nums">{formatearTelefonoPeru(mensaje.telefono)}</span>
            ) : (
              <span>Sin teléfono</span>
            )}
          </li>
        </ul>
        {mensaje.usuario_id !== null && (
          <p className="mt-3 text-sm text-tinta">Escribió con su cuenta de la tienda.</p>
        )}
      </BloqueDetalle>

      <SeccionDetalle titulo="Mensaje">
        <p className="leading-relaxed whitespace-pre-line text-pretty text-tinta [overflow-wrap:anywhere]">
          {mensaje.mensaje}
        </p>
      </SeccionDetalle>

      <div className="flex flex-col gap-3">
        {mensaje.enlace_whatsapp && <BotonWhatsapp href={mensaje.enlace_whatsapp} texto="Responder por WhatsApp" />}
        <a href={enlaceRespuestaCorreo(mensaje.email)} className={clasesBoton({ variante: "outline", tamano: "lg", className: "w-full" })}>
          <IconoCorreo tamano={20} />
          Responder por correo
        </a>
      </div>

      <GestionMensaje key={mensaje.fecha_actualizacion} mensaje={mensaje} alGuardar={alGuardar} />
    </PanelDetalle>
  );
}

function GestionMensaje({ mensaje, alGuardar }: { mensaje: MensajeDetalle; alGuardar: (m: MensajeDetalle) => void }) {
  const toast = useToast();
  const [estado, setEstado] = useState<EstadoMensaje>(mensaje.estado);
  const [nota, setNota] = useState(mensaje.nota_interna);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function guardar(evento: FormEvent) {
    evento.preventDefault();
    if (guardando) return;
    setGuardando(true);
    setError(null);
    try {
      const actualizado = await api.cambiarEstado(mensaje.id, { estado, nota_interna: nota });
      alGuardar(actualizado);
      toast.exito(`Mensaje de ${mensaje.nombre}: ${textoEstadoMensaje(actualizado.estado).toLowerCase()}.`);
    } catch (causa) {
      setError(mensajeDeError(causa, "No se pudo guardar el cambio. Inténtalo de nuevo."));
    } finally {
      setGuardando(false);
    }
  }

  return (
    <SeccionDetalle titulo="Atención del mensaje">
      <form onSubmit={guardar} className="flex flex-col gap-4">
        <Select etiqueta="Estado" value={estado} onChange={(evento) => setEstado(evento.target.value as EstadoMensaje)}>
          {ESTADOS.map((valor) => (
            <option key={valor} value={valor}>
              {textoEstadoMensaje(valor)}
            </option>
          ))}
        </Select>
        <Textarea
          etiqueta="Nota interna"
          rows={4}
          value={nota}
          onChange={(evento) => setNota(evento.target.value)}
          maxLength={MAX_NOTA}
          maxCaracteres={MAX_NOTA}
          longitud={nota.length}
          placeholder="Le escribí por WhatsApp con los tamaños disponibles."
        />
        <p className="-mt-2 text-sm text-tinta">Solo la ve el personal de la tienda.</p>
        {error && (
          <p role="alert" className="rounded-sm bg-peligro-suave px-4 py-3 text-sm text-peligro">
            {error}
          </p>
        )}
        <Button type="submit" aria-disabled={guardando || undefined} className="self-start">
          {guardando ? "Guardando…" : "Guardar cambios"}
        </Button>
        {mensaje.atendido_por && (
          <p className="text-sm text-pretty text-tinta">
            Último cambio de {mensaje.atendido_por} el {formatearFechaHora(mensaje.fecha_actualizacion)}.
          </p>
        )}
      </form>
    </SeccionDetalle>
  );
}
