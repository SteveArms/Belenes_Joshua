"use client";

import Link from "next/link";

import { Button } from "@/components/ui/Button";
import { IconoAlerta, IconoEmblema, IconoEtiqueta, IconoPapelera } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { urlProducto } from "@/lib/catalogo/filtros";
import { formatearPrecio } from "@/lib/formato";
import type { ItemCarrito } from "@/types/carrito";

import { SelectorCantidad } from "./SelectorCantidad";

const plural = new Intl.PluralRules("es-PE");

function quedan(cantidad: number) {
  return plural.select(cantidad) === "one"
    ? `Solo queda ${cantidad} unidad`
    : `Solo quedan ${cantidad} unidades`;
}

const claseEtiqueta = "text-xs font-semibold tracking-wider text-tinta uppercase";

interface PropsFilaCarrito {
  item: ItemCarrito;
  alCambiarCantidad: (item: ItemCarrito, cantidad: number) => void;
  alQuitar: (item: ItemCarrito) => void;
  /** Para los primeros ítems, visibles al cargar la página (LCP). */
  cargaPrioritaria?: boolean;
}

export function FilaCarrito({
  item,
  alCambiarCantidad,
  alQuitar,
  cargaPrioritaria = false,
}: PropsFilaCarrito) {
  const noDisponible = item.avisos.includes("variante_no_disponible");
  const sinStock = item.avisos.includes("sin_stock");
  const atenuado = noDisponible || sinStock;
  const nombre = `${item.producto_nombre}, ${item.variante_nombre}`;
  const enlace = item.producto_slug
    ? urlProducto(item.producto_slug, item.variante_slug || undefined)
    : null;

  return (
    <li>
      <article
        className={`grid grid-cols-[6rem_minmax(0,1fr)] gap-x-4 rounded-lg border border-transparent p-4 shadow-tarjeta sm:grid-cols-[9rem_minmax(0,1fr)] sm:gap-x-6 sm:p-6 ${atenuado ? "bg-crema/70" : "bg-blanco"}`}
      >
        <div
          className={`relative aspect-[4/5] self-start overflow-hidden rounded-md bg-crema sm:row-span-2 ${atenuado ? "opacity-60 grayscale" : ""}`}
        >
          {item.imagen ? (
            <ImagenCloudinary
              src={item.imagen.url}
              alt=""
              fill
              loading={cargaPrioritaria ? "eager" : undefined}
              sizes="(min-width: 640px) 9rem, 6rem"
              className="object-cover outline -outline-offset-1 outline-black/10"
            />
          ) : (
            <div className="flex size-full items-center justify-center text-dorado">
              <IconoEmblema tamano={40} />
            </div>
          )}
        </div>

        <div className="min-w-0">
          <div className="flex items-start justify-between gap-3">
            <h3 className="font-serif text-lg leading-snug font-bold text-balance text-marino-oscuro sm:text-xl">
              {enlace ? (
                <Link href={enlace} className="underline-offset-4 hover:underline">
                  {item.producto_nombre}
                </Link>
              ) : (
                "Producto no disponible"
              )}
            </h3>
            <button
              type="button"
              aria-label={`Quitar ${nombre} del carrito`}
              onClick={() => alQuitar(item)}
              className="-me-2 -mt-1 inline-flex size-10 shrink-0 items-center justify-center rounded-full text-tinta transition-colors duration-150 hover:bg-crema hover:text-peligro"
            >
              <IconoPapelera tamano={20} />
            </button>
          </div>

          {item.variante_nombre ? (
            <p className="mt-2 inline-flex rounded-sm bg-crema px-2.5 py-1 text-xs font-semibold tracking-wider text-marino-oscuro uppercase">
              Tamaño: {item.variante_nombre}
            </p>
          ) : null}
        </div>

        <div className="col-span-2 min-w-0 sm:col-span-1 sm:col-start-2">
          <div className="mt-4 flex flex-wrap items-end justify-between gap-x-6 gap-y-4 rounded-md bg-crema px-4 py-3">
            <div className="flex flex-wrap items-end gap-x-6 gap-y-3">
              <p className="flex flex-col gap-1">
                <span className={claseEtiqueta}>Precio unitario</span>
                <span className="font-semibold text-marino-oscuro tabular-nums">
                  {item.precio_actual ? formatearPrecio(item.precio_actual) : "No disponible"}
                </span>
              </p>
              <SelectorCantidad
                valor={item.cantidad}
                maximo={item.cantidad_maxima}
                nombre={nombre}
                deshabilitado={atenuado}
                alCambiar={(cantidad) => alCambiarCantidad(item, cantidad)}
              />
            </div>
            {item.precio_actual ? (
              <p className="flex flex-col items-end gap-1">
                <span className={claseEtiqueta}>Subtotal</span>
                <span className="font-serif text-2xl leading-none font-bold text-dorado-oscuro tabular-nums">
                  {formatearPrecio(item.subtotal)}
                </span>
              </p>
            ) : null}
          </div>

          <AvisosItem item={item} nombre={nombre} alCambiarCantidad={alCambiarCantidad} alQuitar={alQuitar} />
        </div>
      </article>
    </li>
  );
}

function AvisosItem({
  item,
  nombre,
  alCambiarCantidad,
  alQuitar,
}: Omit<PropsFilaCarrito, "cargaPrioritaria"> & { nombre: string }) {
  const avisos = new Set(item.avisos);
  if (avisos.size === 0) return null;

  if (avisos.has("variante_no_disponible") || avisos.has("sin_stock")) {
    return (
      <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2">
        <p className="flex items-center gap-2 text-sm font-semibold text-peligro">
          <IconoAlerta tamano={18} className="shrink-0" />
          {avisos.has("variante_no_disponible")
            ? "Este producto ya no está disponible."
            : "Este tamaño se agotó."}
        </p>
        <Button variante="outline" tamano="sm" onClick={() => alQuitar(item)}>
          Quitar del carrito
          <span className="sr-only">: {nombre}</span>
        </Button>
      </div>
    );
  }

  return (
    <div className="mt-3 flex flex-col gap-2">
      {avisos.has("precio_cambio") && item.precio_actual ? (
        <p className="flex items-center gap-2 text-sm text-dorado-oscuro">
          <IconoEtiqueta tamano={18} className="shrink-0" />
          El precio cambió de {formatearPrecio(item.precio_al_agregar)} a{" "}
          {formatearPrecio(item.precio_actual)}.
        </p>
      ) : null}
      {avisos.has("stock_insuficiente") ? (
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <p className="flex items-center gap-2 text-sm font-semibold text-peligro">
            <IconoAlerta tamano={18} className="shrink-0" />
            {quedan(item.cantidad_maxima)}.
          </p>
          <Button
            variante="outline"
            tamano="sm"
            onClick={() => alCambiarCantidad(item, item.cantidad_maxima)}
          >
            Ajustar a {item.cantidad_maxima}
            <span className="sr-only">: {nombre}</span>
          </Button>
        </div>
      ) : null}
    </div>
  );
}
