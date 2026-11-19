"use client";

import Link from "next/link";
import { useEffect, type ReactNode } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import {
  IconoAlerta,
  IconoBolsa,
  IconoCalendario,
  IconoCheckCirculo,
  IconoPin,
  IconoUsuario,
  IconoWhatsapp,
} from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { formatearFechaHora, formatearPrecio } from "@/lib/formato";
import type { ConfiguracionTienda, Pedido } from "@/types/facturacion";

import { ESTADOS, EstadoPedido, recorrido } from "./EstadoPedido";

const plural = new Intl.PluralRules("es-PE");

function piezas(cantidad: number) {
  return plural.select(cantidad) === "one" ? "1 pieza" : `${cantidad} piezas`;
}

function claveWhatsapp(codigo: string) {
  return `pedido-whatsapp-${codigo}`;
}

// Abre WhatsApp una sola vez por pedido; si el navegador lo bloquea, queda el botón.
function abrirWhatsappLaPrimeraVez(codigo: string, enlace: string) {
  try {
    if (localStorage.getItem(claveWhatsapp(codigo))) return;
    localStorage.setItem(claveWhatsapp(codigo), "1");
  } catch {
    return;
  }
  const ventana = window.open(enlace, "_blank");
  if (ventana) ventana.opener = null;
}

interface Props {
  pedido: Pedido;
  configuracion: ConfiguracionTienda | null;
  /** Solo en la página de confirmación: abre WhatsApp al llegar. */
  abrirWhatsapp?: boolean;
}

export function DetallePedido({ pedido, configuracion, abrirWhatsapp = false }: Props) {
  const { usuario } = useAuth();
  const pendiente = pedido.estado === "pendiente";
  const terminadoSinEntrega = pedido.estado === "cancelado" || pedido.estado === "vencido";
  const enlace = pedido.enlace_whatsapp;
  const unidades = pedido.lineas.reduce((suma, linea) => suma + linea.cantidad, 0);

  useEffect(() => {
    if (abrirWhatsapp && pendiente && enlace) abrirWhatsappLaPrimeraVez(pedido.codigo, enlace);
  }, [abrirWhatsapp, pendiente, enlace, pedido.codigo]);

  const { titulo, descripcion } = ESTADOS[pedido.estado];

  return (
    <div className="pb-16 sm:pb-20">
      <section className="luz-vela pt-12 pb-10 sm:pt-16">
        <Container className="flex flex-col items-center text-center">
          <span className="flex size-16 items-center justify-center rounded-xl bg-dorado shadow-tarjeta">
            <span className="flex size-12 items-center justify-center rounded-lg bg-blanco text-dorado-oscuro">
              {terminadoSinEntrega ? <IconoAlerta tamano={28} /> : <IconoCheckCirculo tamano={28} />}
            </span>
          </span>
          <p className="mt-6 rounded-full bg-linea px-3 py-1 text-xs font-semibold tracking-[0.15em] text-tinta uppercase">
            {pendiente ? "Falta un paso" : "Estado de tu pedido"}
          </p>
          <h1 className="mt-4 max-w-2xl font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro sm:text-4xl lg:text-5xl">
            {titulo}
          </h1>
          <p className="mt-4 max-w-xl text-pretty text-tinta">{descripcion}</p>
          {pedido.estado === "cancelado" && pedido.motivo_cancelacion ? (
            <p className="mt-2 max-w-xl text-sm text-pretty text-tinta">
              Motivo: {pedido.motivo_cancelacion}
            </p>
          ) : null}

          <div className="mt-6 flex flex-wrap items-center justify-center gap-3 rounded-lg bg-blanco px-5 py-3 shadow-tarjeta">
            <span className="text-xs font-semibold tracking-wider text-tinta uppercase">
              Código del pedido
            </span>
            <span className="font-serif text-xl font-bold text-marino-oscuro tabular-nums">
              {pedido.codigo}
            </span>
            <EstadoPedido estado={pedido.estado} />
          </div>

          {pendiente ? (
            <div className="mt-8 flex w-full max-w-md flex-col items-center gap-3">
              {enlace ? (
                <>
                  <a
                    href={enlace}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={clasesBoton({ tamano: "lg", className: "w-full" })}
                  >
                    <IconoWhatsapp tamano={20} className="shrink-0" />
                    Enviar pedido por WhatsApp
                    <span className="sr-only"> (se abre en otra pestaña)</span>
                  </a>
                  <p className="text-sm text-pretty text-tinta">
                    Si WhatsApp no se abrió solo, usa este botón.
                  </p>
                </>
              ) : (
                <p className="text-sm text-pretty text-tinta">
                  Te escribiremos por WhatsApp al {pedido.telefono} para coordinar el pago.
                </p>
              )}
              {pedido.expira_en ? (
                <p className="rounded-md bg-dorado-suave px-4 py-3 text-sm text-pretty text-dorado-oscuro">
                  Tus productos están reservados hasta el{" "}
                  <strong className="font-semibold">{formatearFechaHora(pedido.expira_en)}</strong>
                </p>
              ) : null}
            </div>
          ) : null}
        </Container>
      </section>

      <Container className="flex flex-col gap-8">
        {!terminadoSinEntrega ? (
          <Recorrido pedido={pedido} />
        ) : null}

        <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_24rem] lg:items-start">
          <Card as="section" aria-labelledby="titulo-productos-pedido">
            <div className="flex items-center justify-between gap-4">
              <h2
                id="titulo-productos-pedido"
                className="font-serif text-2xl font-bold text-marino-oscuro"
              >
                Productos del pedido
              </h2>
              <span className="rounded-sm bg-crema px-2.5 py-1 text-xs font-semibold tracking-wider whitespace-nowrap text-tinta uppercase">
                {piezas(unidades)}
              </span>
            </div>

            <ul className="mt-5 flex flex-col divide-y divide-linea">
              {pedido.lineas.map((linea) => (
                <li key={linea.variante_id} className="flex gap-4 py-4 first:pt-0">
                  <div className="relative size-16 shrink-0 overflow-hidden rounded-sm bg-crema sm:size-20">
                    {linea.imagen_url ? (
                      <ImagenCloudinary
                        src={linea.imagen_url}
                        alt=""
                        fill
                        sizes="5rem"
                        className="object-cover outline -outline-offset-1 outline-black/10"
                      />
                    ) : null}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="font-medium text-pretty text-marino-oscuro">
                      {linea.nombre_producto}
                    </p>
                    <p className="mt-1 text-sm text-tinta">
                      <span className="whitespace-nowrap">Tamaño {linea.nombre_variante}</span> ·{" "}
                      <span className="whitespace-nowrap">Cantidad {linea.cantidad}</span>
                    </p>
                    <p className="mt-1 text-sm text-tinta tabular-nums">
                      {formatearPrecio(linea.precio_unitario)} c/u
                    </p>
                  </div>
                  <p className="font-serif font-bold whitespace-nowrap text-dorado-oscuro tabular-nums">
                    {formatearPrecio(linea.subtotal)}
                  </p>
                </li>
              ))}
            </ul>

            <div className="mt-2 rounded-md bg-crema p-4 sm:p-5">
              <dl className="flex flex-col gap-3 text-sm">
                <div className="flex justify-between gap-4">
                  <dt>Subtotal</dt>
                  <dd className="font-semibold text-marino-oscuro tabular-nums">
                    {formatearPrecio(pedido.subtotal)}
                  </dd>
                </div>
                <div className="flex justify-between gap-4">
                  <dt>{pedido.metodo_entrega_nombre}</dt>
                  <dd className="font-semibold text-dorado-oscuro tabular-nums">
                    {Number(pedido.costo_envio) === 0 ? "Gratis" : formatearPrecio(pedido.costo_envio)}
                  </dd>
                </div>
              </dl>
              <div className="mt-4 flex items-end justify-between gap-4 border-t border-linea pt-4">
                <p className="font-serif text-2xl font-bold text-marino-oscuro">
                  {pendiente ? "Total a pagar" : "Total"}
                </p>
                <p className="font-serif text-3xl leading-none font-bold text-dorado-oscuro tabular-nums">
                  {formatearPrecio(pedido.total)}
                </p>
              </div>
            </div>
          </Card>

          <Card as="section" aria-labelledby="titulo-datos-pedido">
            <h2
              id="titulo-datos-pedido"
              className="flex items-center gap-2 font-serif text-2xl font-bold text-marino-oscuro"
            >
              <IconoBolsa tamano={20} className="shrink-0 text-dorado" />
              Datos del pedido
            </h2>
            <dl className="mt-5 flex flex-col divide-y divide-linea">
              <Dato icono={<IconoCalendario tamano={18} />} etiqueta="Fecha y hora">
                {formatearFechaHora(pedido.fecha_creacion)}
              </Dato>
              <Dato icono={<IconoWhatsapp tamano={18} />} etiqueta="Pago">
                Por WhatsApp: Yape, Plin o transferencia
              </Dato>
              <Dato icono={<IconoPin tamano={18} />} etiqueta={pedido.metodo_entrega_nombre}>
                <Entrega pedido={pedido} configuracion={configuracion} />
              </Dato>
              <Dato icono={<IconoUsuario tamano={18} />} etiqueta="Contacto">
                <span className="block font-semibold text-marino-oscuro">
                  {pedido.nombre_completo}
                </span>
                <span className="block">Celular: {pedido.telefono}</span>
                {pedido.email ? <span className="block break-all">{pedido.email}</span> : null}
                {pedido.notas ? <span className="mt-1 block">Notas: {pedido.notas}</span> : null}
              </Dato>
            </dl>
          </Card>
        </div>

        <Card className="flex flex-col items-center px-6 py-10 text-center">
          <p className="text-xs font-semibold tracking-[0.15em] text-dorado-oscuro uppercase">
            Sigue armando tu Navidad
          </p>
          <h2 className="mt-2 font-serif text-2xl font-bold text-balance text-marino-oscuro sm:text-3xl">
            ¿Quieres completar tu Belén con más piezas?
          </h2>
          <div className="mt-6 flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
            <Link href="/" className={clasesBoton({ tamano: "lg" })}>
              Volver a la tienda
            </Link>
            {usuario ? (
              <Link href="/perfil#pedidos" className={clasesBoton({ tamano: "lg", variante: "outline" })}>
                Ver mis pedidos
              </Link>
            ) : null}
          </div>
        </Card>
      </Container>
    </div>
  );
}

function Dato({ icono, etiqueta, children }: { icono: ReactNode; etiqueta: string; children: ReactNode }) {
  return (
    <div className="flex gap-3 py-4 first:pt-0 last:pb-0">
      <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-crema text-dorado-oscuro">
        {icono}
      </span>
      <div className="min-w-0">
        <dt className="text-xs font-semibold tracking-wider text-tinta uppercase">{etiqueta}</dt>
        <dd className="mt-1 text-sm text-pretty text-tinta">{children}</dd>
      </div>
    </div>
  );
}

function Entrega({ pedido, configuracion }: { pedido: Pedido; configuracion: ConfiguracionTienda | null }) {
  if (pedido.metodo_entrega === "envio_domicilio") {
    return (
      <>
        <span className="block font-semibold text-marino-oscuro">
          {pedido.direccion}, {pedido.distrito}
        </span>
        <span className="block">Referencia: {pedido.referencia}</span>
      </>
    );
  }
  if (!configuracion?.direccion_local) {
    return <>Te enviaremos la dirección del local por WhatsApp.</>;
  }
  return (
    <>
      <span className="block font-semibold text-marino-oscuro">{configuracion.direccion_local}</span>
      {configuracion.referencia_local ? (
        <span className="block">{configuracion.referencia_local}</span>
      ) : null}
      {configuracion.horario_atencion ? (
        <span className="mt-1 block">{configuracion.horario_atencion}</span>
      ) : null}
    </>
  );
}

function Recorrido({ pedido }: { pedido: Pedido }) {
  const pasos = recorrido(pedido.metodo_entrega);
  const actual = pasos.indexOf(pedido.estado);

  return (
    <Card as="section" aria-labelledby="titulo-recorrido" className="-mt-2">
      <div className="flex flex-col gap-2 rounded-md bg-crema px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
            Seguimiento
          </p>
          <h2 id="titulo-recorrido" className="mt-1 font-serif text-2xl font-bold text-marino-oscuro">
            El camino de tu pedido
          </h2>
        </div>
        <p className="text-sm text-tinta">{pedido.metodo_entrega_nombre}</p>
      </div>

      <ol className="mt-6 flex flex-col gap-3 sm:grid sm:grid-cols-5 sm:gap-2">
        {pasos.map((paso, indice) => {
          const hecho = indice < actual;
          const esActual = indice === actual;
          const etiqueta = paso === "pendiente" ? "Registrado" : ESTADOS[paso].etiqueta;
          return (
            <li
              key={paso}
              aria-current={esActual ? "step" : undefined}
              className="relative flex items-center gap-3 sm:flex-col sm:gap-0 sm:text-center"
            >
              {indice > 0 ? (
                <span
                  aria-hidden
                  className={`absolute top-5 right-1/2 hidden h-0.5 w-full -translate-y-1/2 sm:block ${indice <= actual ? "bg-dorado" : "bg-linea"}`}
                />
              ) : null}
              <span
                className={`relative flex size-10 items-center justify-center rounded-md text-sm font-semibold ${
                  esActual
                    ? "bg-marino text-blanco"
                    : hecho
                      ? "bg-dorado-oscuro text-blanco"
                      : "bg-linea text-tinta"
                }`}
              >
                {hecho ? <IconoCheckCirculo tamano={18} /> : indice + 1}
              </span>
              <span
                className={`text-sm leading-snug font-semibold text-pretty sm:mt-2 sm:text-xs ${esActual ? "text-marino-oscuro" : "text-tinta"}`}
              >
                {etiqueta}
              </span>
              {hecho ? <span className="sr-only"> (completado)</span> : null}
            </li>
          );
        })}
      </ol>
    </Card>
  );
}
