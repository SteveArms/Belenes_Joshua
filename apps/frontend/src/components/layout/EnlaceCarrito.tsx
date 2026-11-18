"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState, type PointerEvent } from "react";

import { useCarrito } from "@/components/carrito/CarritoProvider";
import { clasesBoton } from "@/components/ui/Button";
import { IconoAlerta, IconoBolsa, IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { formatearPrecio } from "@/lib/formato";
import type { ItemCarrito, ResumenCarrito } from "@/types/carrito";

const reglasPlural = new Intl.PluralRules("es");
const MAXIMO_VISIBLES = 3;
// Pequeños retrasos para que el panel no parpadee al cruzar el header con el cursor.
const RETRASO_APERTURA_MS = 120;
const RETRASO_CIERRE_MS = 250;
const AVISOS_BLOQUEANTES = new Set(["stock_insuficiente", "sin_stock", "variante_no_disponible"]);

function etiquetaCarrito(cantidad: number) {
  if (cantidad === 0) return "Carrito";
  return reglasPlural.select(cantidad) === "one"
    ? `Carrito, ${cantidad} producto`
    : `Carrito, ${cantidad} productos`;
}

function piezas(cantidad: number) {
  return reglasPlural.select(cantidad) === "one" ? "1 pieza" : `${cantidad} piezas`;
}

/**
 * Ícono del carrito. Con ratón, al pasar por encima muestra un adelanto del carrito;
 * en táctil y con teclado el enlace lleva directo a /carrito, donde está todo.
 */
export function EnlaceCarrito({ className }: { className: string }) {
  const { resumen, totalUnidades } = useCarrito();
  const id = useId();
  const [abierto, setAbierto] = useState(false);
  // El contenido se monta al abrir por primera vez: así sus miniaturas no se descargan
  // en cada página ni se confunden con la imagen principal en el aviso de LCP de Next.
  const [usado, setUsado] = useState(false);
  const temporizador = useRef<ReturnType<typeof setTimeout>>(undefined);

  function programar(abrir: boolean) {
    clearTimeout(temporizador.current);
    temporizador.current = setTimeout(
      () => {
        setAbierto(abrir);
        if (abrir) setUsado(true);
      },
      abrir ? RETRASO_APERTURA_MS : RETRASO_CIERRE_MS,
    );
  }

  function alEntrarIcono(evento: PointerEvent) {
    // La ruta se lee al pasar el cursor: con usePathname el header necesitaría <Suspense>.
    const enElCarrito = window.location.pathname === "/carrito";
    if (evento.pointerType !== "mouse" || enElCarrito || !resumen) return;
    programar(true);
  }

  function alSalir(evento: PointerEvent) {
    if (evento.pointerType === "mouse") programar(false);
  }

  function cerrar() {
    clearTimeout(temporizador.current);
    setAbierto(false);
  }

  useEffect(() => {
    if (!abierto) return;
    function alPulsarTecla(evento: KeyboardEvent) {
      if (evento.key === "Escape") cerrar();
    }
    document.addEventListener("keydown", alPulsarTecla);
    return () => document.removeEventListener("keydown", alPulsarTecla);
  }, [abierto]);

  useEffect(() => () => clearTimeout(temporizador.current), []);

  const visible = abierto && resumen !== null;

  return (
    // Ícono y panel escuchan por separado: si el panel se oculta bajo el cursor (Esc),
    // volver al ícono siempre dispara un pointerenter nuevo.
    <div className="relative">
      <Link
        href="/carrito"
        aria-label={etiquetaCarrito(totalUnidades)}
        onClick={cerrar}
        onPointerEnter={alEntrarIcono}
        onPointerLeave={alSalir}
        className={className}
      >
        <IconoBolsa tamano={22} />
        {totalUnidades > 0 && (
          <span
            aria-hidden
            className="absolute end-0.5 top-0.5 inline-flex min-w-4.5 items-center justify-center rounded-full bg-dorado-oscuro px-1 text-[0.625rem] leading-4.5 font-bold text-blanco tabular-nums"
          >
            {totalUnidades > 99 ? "99+" : totalUnidades}
          </span>
        )}
      </Link>

      {/* El pt-2 cubre el hueco con el ícono: el cursor puede bajar al panel sin cerrarlo. */}
      <div
        id={`${id}-adelanto`}
        inert={!visible}
        onPointerEnter={() => clearTimeout(temporizador.current)}
        onPointerLeave={alSalir}
        className={`absolute end-0 top-full z-50 w-[min(22rem,calc(100vw-2rem))] pt-2 transition-[opacity,translate,visibility] duration-150 ease-out ${
          visible ? "visible opacity-100" : "invisible opacity-0 motion-safe:-translate-y-1"
        }`}
      >
        {usado && resumen ? <Adelanto resumen={resumen} alNavegar={cerrar} /> : null}
      </div>
    </div>
  );
}

function Adelanto({ resumen, alNavegar }: { resumen: ResumenCarrito; alNavegar: () => void }) {
  const { items } = resumen;

  if (items.length === 0) {
    return (
      <div className="rounded-lg border border-transparent bg-blanco p-6 text-center shadow-flotante">
        <p className="font-serif text-lg font-bold text-marino-oscuro">Tu carrito está vacío</p>
        <p className="mt-1 text-sm text-pretty text-tinta">
          Descubre las piezas hechas a mano en nuestro taller.
        </p>
        <Link
          href="/catalogo"
          onClick={alNavegar}
          className={clasesBoton({ variante: "outline", className: "mt-4 w-full" })}
        >
          Ver catálogo
        </Link>
      </div>
    );
  }

  // Lo último que se agregó aparece primero.
  const recientes = items.slice(-MAXIMO_VISIBLES).reverse();
  const restantes = items.length - recientes.length;

  return (
    <section
      aria-label="Adelanto del carrito"
      className="overflow-hidden rounded-lg border border-transparent bg-blanco shadow-flotante"
    >
      <div className="flex items-baseline justify-between gap-4 border-b border-linea px-5 py-3">
        <p className="font-serif text-lg font-bold text-marino-oscuro">Tu carrito</p>
        <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
          {piezas(resumen.total_unidades)}
        </p>
      </div>

      <ul className="flex flex-col divide-y divide-linea px-5">
        {recientes.map((item) => (
          <FilaAdelanto key={item.id} item={item} />
        ))}
      </ul>

      {restantes > 0 ? (
        <p className="px-5 pb-1 text-sm text-tinta">
          {restantes === 1 ? "y 1 producto más" : `y ${restantes} productos más`}
        </p>
      ) : null}

      <div className="mt-2 border-t border-linea px-5 pt-4 pb-5">
        {!resumen.puede_continuar ? (
          <p className="mb-3 flex gap-2 text-sm text-pretty text-peligro">
            <IconoAlerta tamano={18} className="mt-0.5 shrink-0" />
            Algunos productos necesitan revisión antes de pagar.
          </p>
        ) : null}
        <p className="flex items-baseline justify-between gap-4">
          <span className="text-tinta">Subtotal</span>
          <span className="font-serif text-xl font-bold text-dorado-oscuro tabular-nums">
            {formatearPrecio(resumen.subtotal)}
          </span>
        </p>
        <p className="mt-1 text-xs text-tinta">El envío se calcula al pagar.</p>
        <Link
          href="/carrito"
          onClick={alNavegar}
          className={clasesBoton({ className: "mt-4 w-full" })}
        >
          Ver carrito
        </Link>
      </div>
    </section>
  );
}

function FilaAdelanto({ item }: { item: ItemCarrito }) {
  const bloqueado = item.avisos.some((aviso) => AVISOS_BLOQUEANTES.has(aviso));
  return (
    <li className="flex items-center gap-3 py-3">
      <div
        className={`relative aspect-[4/5] w-12 shrink-0 overflow-hidden rounded-sm bg-crema ${bloqueado ? "opacity-60 grayscale" : ""}`}
      >
        {item.imagen ? (
          <ImagenCloudinary
            src={item.imagen.url}
            alt=""
            fill
            sizes="3rem"
            className="object-cover outline -outline-offset-1 outline-black/10"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-dorado">
            <IconoEmblema tamano={20} />
          </div>
        )}
      </div>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-semibold text-marino-oscuro">
          {item.producto_nombre || "Producto no disponible"}
        </p>
        <p className="text-xs text-tinta">
          {item.variante_nombre ? `${item.variante_nombre} · ` : null}Cant. {item.cantidad}
        </p>
        {bloqueado ? (
          <p className="text-xs font-semibold text-peligro">Revisar en el carrito</p>
        ) : null}
      </div>
      {item.precio_actual ? (
        <p className="text-sm font-semibold whitespace-nowrap text-marino-oscuro tabular-nums">
          {formatearPrecio(item.subtotal)}
        </p>
      ) : null}
    </li>
  );
}
