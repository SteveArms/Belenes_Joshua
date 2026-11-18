"use client";

import Link from "next/link";
import { useId, useRef, useState } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { Button, clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { Dialogo } from "@/components/ui/Dialogo";
import {
  IconoAlerta,
  IconoBolsa,
  IconoCargando,
  IconoEmblema,
  IconoFlecha,
  IconoPapelera,
} from "@/components/ui/Iconos";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { formatearPrecio } from "@/lib/formato";
import type { ItemCarrito, ResumenCarrito } from "@/types/carrito";

import { useCarrito } from "./CarritoProvider";
import { FilaCarrito } from "./FilaCarrito";

const plural = new Intl.PluralRules("es-PE");

function esUna(cantidad: number) {
  return plural.select(cantidad) === "one";
}

function piezas(cantidad: number) {
  return `${cantidad} ${esUna(cantidad) ? "pieza" : "piezas"}`;
}

function piezasSeleccionadas(cantidad: number) {
  return esUna(cantidad) ? "1 pieza seleccionada" : `${cantidad} piezas seleccionadas`;
}

function avisoVaciado(cantidad: number) {
  return esUna(cantidad)
    ? "Se quitará 1 pieza del carrito. Puedes volver a agregarla desde el catálogo."
    : `Se quitarán las ${cantidad} piezas del carrito. Puedes volver a agregarlas desde el catálogo.`;
}

function mensajeError(error: unknown) {
  return error instanceof ErrorApi
    ? error.detalle
    : "No se pudo actualizar el carrito. Revisa tu conexión e inténtalo de nuevo.";
}

const RUTA_CHECKOUT = "/checkout";
const PASOS = ["Carrito", "Envío", "Pago"];

export function PaginaCarrito() {
  const { resumen, cargando, recargar, actualizarCantidad, eliminar, vaciar } = useCarrito();
  const toast = useToast();
  const titulo = useRef<HTMLHeadingElement>(null);
  const motivoId = useId();
  const [confirmarVaciado, setConfirmarVaciado] = useState(false);
  const [vaciando, setVaciando] = useState(false);

  if (!resumen) {
    return cargando ? <EsqueletoCarrito /> : <ErrorCarga alReintentar={recargar} />;
  }

  async function cambiarCantidad(item: ItemCarrito, cantidad: number) {
    try {
      await actualizarCantidad(item.id, cantidad);
    } catch (error) {
      toast.error(mensajeError(error));
    }
  }

  async function quitar(item: ItemCarrito) {
    // El botón desaparece con el ítem: el foco pasa al título para no perderse.
    titulo.current?.focus();
    try {
      await eliminar(item.id);
    } catch (error) {
      toast.error(mensajeError(error));
    }
  }

  async function vaciarCarrito() {
    if (vaciando) return;
    setVaciando(true);
    try {
      await vaciar();
      setConfirmarVaciado(false);
    } catch (error) {
      toast.error(mensajeError(error));
    } finally {
      setVaciando(false);
    }
  }

  const vacio = resumen.items.length === 0;

  return (
    <div className={vacio ? "pb-20" : "lg:pb-20"}>
      <Container className="pt-6 sm:pt-8">
        <nav aria-label="Ruta de navegación">
          <ol className="flex flex-wrap items-center gap-2 text-sm text-tinta">
            <li>
              <Link href="/" className="underline-offset-4 hover:underline">
                Inicio
              </Link>
            </li>
            <li aria-hidden className="text-dorado">
              +
            </li>
            <li aria-current="page" className="font-medium text-marino-oscuro">
              Carrito
            </li>
          </ol>
        </nav>

        <div className="mt-8 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-xs font-semibold tracking-[0.15em] text-dorado-oscuro uppercase">
              Taller artesanal en Arequipa
            </p>
            <h1
              ref={titulo}
              tabIndex={-1}
              className="mt-3 font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro outline-none sm:text-4xl lg:text-5xl"
            >
              Tu carrito navideño
            </h1>
            {!vacio ? (
              <p className="mt-3 text-tinta">{piezasSeleccionadas(resumen.total_unidades)}</p>
            ) : null}
          </div>
          {!vacio ? <Pasos /> : null}
        </div>
      </Container>

      <Container className="mt-8">
        {vacio ? (
          <CarritoVacio />
        ) : (
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start xl:grid-cols-[minmax(0,1fr)_25rem]">
            <section aria-labelledby="titulo-productos">
              <h2 id="titulo-productos" className="sr-only">
                Productos en el carrito
              </h2>
              <ul className="flex flex-col gap-4">
                {resumen.items.map((item, indice) => (
                  <FilaCarrito
                    key={item.id}
                    item={item}
                    cargaPrioritaria={indice < 2}
                    alCambiarCantidad={cambiarCantidad}
                    alQuitar={quitar}
                  />
                ))}
              </ul>

              <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
                <Link
                  href="/catalogo"
                  className="inline-flex items-center gap-2 text-sm font-semibold tracking-wide text-marino-oscuro uppercase underline-offset-4 hover:underline"
                >
                  <IconoFlecha tamano={16} className="rotate-180 rtl:rotate-0" />
                  Seguir comprando
                </Link>
                <Button variante="outline" tamano="sm" onClick={() => setConfirmarVaciado(true)}>
                  <IconoPapelera tamano={16} />
                  Vaciar carrito
                </Button>
              </div>
            </section>

            <ResumenPedido resumen={resumen} motivoId={motivoId} />
          </div>
        )}
      </Container>

      {vacio ? null : <BarraPago resumen={resumen} motivoId={motivoId} />}

      <Dialogo
        abierto={confirmarVaciado}
        alCerrar={() => setConfirmarVaciado(false)}
        titulo="¿Vaciar el carrito?"
        descripcion={avisoVaciado(resumen.total_unidades)}
      >
        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <Button variante="outline" data-autofocus onClick={() => setConfirmarVaciado(false)}>
            Cancelar
          </Button>
          <Button
            variante="peligro"
            aria-disabled={vaciando || undefined}
            onClick={vaciarCarrito}
          >
            Vaciar carrito
            {vaciando && <IconoCargando tamano={16} />}
          </Button>
        </div>
      </Dialogo>
    </div>
  );
}

function Pasos() {
  return (
    <ol aria-label="Pasos de la compra" className="flex items-center gap-3 text-xs font-semibold tracking-wider uppercase">
      {PASOS.map((paso, indice) => {
        const actual = indice === 0;
        return (
          <li key={paso} aria-current={actual ? "step" : undefined} className="flex items-center gap-3">
            {indice > 0 ? <span aria-hidden className="h-px w-8 bg-linea sm:w-12" /> : null}
            <span className={`flex items-center gap-2 ${actual ? "text-marino-oscuro" : "text-tinta"}`}>
              <span
                aria-hidden
                className={`size-2 rounded-full ${actual ? "bg-dorado-oscuro" : "bg-bruma"}`}
              />
              {indice + 1}. {paso}
            </span>
          </li>
        );
      })}
    </ol>
  );
}

function ResumenPedido({ resumen, motivoId }: { resumen: ResumenCarrito; motivoId: string }) {
  const { usuario } = useAuth();
  const id = useId();
  const bloqueado = !resumen.puede_continuar;
  const total = formatearPrecio(resumen.subtotal);

  return (
    <>
      <Card as="section" aria-labelledby={`${id}-titulo`} className="lg:sticky lg:top-26">
        <div className="flex items-center justify-between gap-4 rounded-md bg-crema px-4 py-3">
          <h2 id={`${id}-titulo`} className="font-serif text-2xl font-bold text-marino-oscuro">
            Resumen del pedido
          </h2>
          <span className="text-xs font-semibold tracking-wider whitespace-nowrap text-dorado-oscuro uppercase">
            {piezas(resumen.total_unidades)}
          </span>
        </div>

        <dl className="mt-5 flex flex-col gap-4">
          <div className="flex items-baseline justify-between gap-4">
            <dt>Subtotal</dt>
            <dd className="font-semibold text-marino-oscuro tabular-nums">{total}</dd>
          </div>
          <div className="flex items-baseline justify-between gap-4">
            <dt>Envío</dt>
            <dd className="text-end text-sm text-tinta">Se calcula en el siguiente paso</dd>
          </div>
        </dl>

        <div className="mt-5 flex items-end justify-between gap-4 rounded-md bg-crema px-4 py-4">
          <p className="flex flex-col">
            <span className="text-xs font-semibold tracking-wider text-tinta uppercase">
              Envío no incluido
            </span>
            <span className="font-serif text-2xl font-bold text-marino-oscuro">Total</span>
          </p>
          <p className="font-serif text-3xl leading-none font-bold text-dorado-oscuro tabular-nums">
            {total}
          </p>
        </div>

        {bloqueado ? (
          <p id={motivoId} className="mt-5 flex gap-2 text-sm text-pretty text-peligro">
            <IconoAlerta tamano={18} className="mt-0.5 shrink-0" />
            Revisa los productos marcados: algunos ya no tienen stock suficiente o no están
            disponibles. Ajústalos o quítalos para continuar.
          </p>
        ) : null}

        <BotonPago resumen={resumen} motivoId={motivoId} className="mt-5 w-full max-lg:hidden" />

        {!usuario ? (
          <p className="mt-3 text-center text-sm text-pretty text-tinta">
            Inicia sesión para completar la compra. Tu carrito se conserva.
          </p>
        ) : null}
      </Card>

      <p role="status" className="sr-only">
        {`${piezas(resumen.total_unidades)} en el carrito. Total: ${total}.`}
      </p>
    </>
  );
}

function BarraPago({ resumen, motivoId }: { resumen: ResumenCarrito; motivoId: string }) {
  return (
    // Sticky y no fixed: se detiene al final del carrito y no tapa el footer.
    <div className="sticky bottom-0 z-30 mt-10 border-t border-linea bg-blanco/95 shadow-tarjeta backdrop-blur-md lg:hidden">
      <Container className="flex items-center justify-between gap-4 py-3">
        <p className="flex flex-col">
          <span className="text-xs font-semibold tracking-wider text-tinta uppercase">Total</span>
          <span className="font-serif text-2xl leading-none font-bold text-dorado-oscuro tabular-nums">
            {formatearPrecio(resumen.subtotal)}
          </span>
        </p>
        <BotonPago resumen={resumen} motivoId={motivoId} className="flex-1 sm:flex-none" />
      </Container>
    </div>
  );
}

function BotonPago({
  resumen,
  motivoId,
  className,
}: {
  resumen: ResumenCarrito;
  motivoId: string;
  className: string;
}) {
  const { usuario } = useAuth();
  if (!resumen.puede_continuar) {
    return (
      <Button tamano="lg" disabled aria-describedby={motivoId} className={className}>
        Proceder al pago
      </Button>
    );
  }
  const destino = usuario ? RUTA_CHECKOUT : `/login?siguiente=${RUTA_CHECKOUT}`;
  return (
    <Link href={destino} className={clasesBoton({ tamano: "lg", className })}>
      Proceder al pago
      <IconoFlecha tamano={18} />
    </Link>
  );
}

function CarritoVacio() {
  return (
    <Card className="mx-auto flex max-w-xl flex-col items-center px-6 py-12 text-center sm:px-10">
      <span className="flex size-16 items-center justify-center rounded-full bg-crema text-dorado">
        <IconoBolsa tamano={30} />
      </span>
      <h2 className="mt-6 font-serif text-2xl font-bold text-balance text-marino-oscuro">
        Tu carrito está vacío
      </h2>
      <p className="mt-3 text-pretty text-tinta">
        Descubre pesebres y complementos tallados a mano en nuestro taller de Arequipa, y arma la
        Navidad de tu hogar pieza por pieza.
      </p>
      <Link href="/catalogo" className={clasesBoton({ tamano: "lg", className: "mt-8" })}>
        Ver catálogo
      </Link>
    </Card>
  );
}

function ErrorCarga({ alReintentar }: { alReintentar: () => Promise<void> }) {
  return (
    <Container className="py-20">
      <Card className="mx-auto flex max-w-xl flex-col items-center px-6 py-12 text-center">
        <IconoEmblema tamano={48} className="text-dorado" />
        <h1 className="mt-6 font-serif text-2xl font-bold text-marino-oscuro">
          No se pudo cargar el carrito
        </h1>
        <p className="mt-3 text-pretty text-tinta">Revisa tu conexión e inténtalo de nuevo.</p>
        <Button className="mt-8" onClick={() => alReintentar()}>
          Reintentar
        </Button>
      </Card>
    </Container>
  );
}

const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

function EsqueletoCarrito() {
  return (
    <Container className="pt-8 pb-20">
      <div role="status" aria-label="Cargando el carrito">
        <div className={`h-3 w-32 ${tono}`} />
        <div className={`mt-8 h-3 w-48 ${tono}`} />
        <div className={`mt-4 h-12 w-full max-w-lg ${tono}`} />
        <div className="mt-8 grid gap-8 lg:grid-cols-[minmax(0,1fr)_22rem] xl:grid-cols-[minmax(0,1fr)_25rem]">
          <div className="flex flex-col gap-4">
            <div className={`h-48 rounded-lg ${tono}`} />
            <div className={`h-48 rounded-lg ${tono}`} />
          </div>
          <div className={`h-80 rounded-lg ${tono}`} />
        </div>
      </div>
    </Container>
  );
}
