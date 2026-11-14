import Link from "next/link";

import { Badge } from "@/components/ui/Badge";
import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { IconoBolsa, IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { formatearPrecio } from "@/lib/formato";
import type { ProductoResumen } from "@/types/catalogo";

interface PropsTarjetaProducto {
  producto: ProductoResumen;
  nivelTitulo?: "h2" | "h3";
  /** Para las tarjetas visibles en la primera pantalla (LCP). */
  cargaPrioritaria?: boolean;
  sizes?: string;
}

export function TarjetaProducto({
  producto,
  nivelTitulo = "h3",
  cargaPrioritaria = false,
  sizes = "(min-width: 1024px) 25vw, (min-width: 640px) 50vw, 100vw",
}: PropsTarjetaProducto) {
  const Titulo = nivelTitulo;
  const enlace = `/productos/${producto.slug}`;
  const { imagen_principal: imagen, porcentaje_descuento: descuento } = producto;

  return (
    <Card as="article" relleno={false} className="group @container relative flex size-full flex-col">
      <div className="relative aspect-square bg-crema">
        {imagen ? (
          <ImagenCloudinary
            src={imagen.url}
            alt={imagen.texto_alternativo}
            fill
            sizes={sizes}
            loading={cargaPrioritaria ? "eager" : undefined}
            fetchPriority={cargaPrioritaria ? "high" : undefined}
            className="object-cover outline -outline-offset-1 outline-black/10"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-dorado">
            <IconoEmblema tamano={48} />
          </div>
        )}
        {descuento ? (
          // El descuento se anuncia junto al precio; aquí es solo visual.
          <Badge variante="dorado" aria-hidden className="absolute start-3 top-3">
            −{descuento}&nbsp;%
          </Badge>
        ) : null}
      </div>

      <div className="flex flex-1 flex-col p-4 @3xs:p-5">
        <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
          {producto.categoria.nombre}
        </p>
        <Titulo className="mt-2 font-serif text-base leading-snug font-bold text-balance text-marino-oscuro @3xs:text-lg">
          <Link
            href={enlace}
            className="underline-offset-4 outline-none group-hover:underline after:absolute after:inset-0 after:rounded-lg focus-visible:after:outline-2 focus-visible:after:-outline-offset-2 focus-visible:after:outline-marino"
          >
            {producto.nombre}
          </Link>
        </Titulo>

        <p className="mt-auto flex flex-wrap items-baseline gap-x-2 pt-4">
          <span className="sr-only">Precio: </span>
          <span className="text-lg font-bold text-dorado-oscuro tabular-nums @3xs:text-xl">
            {formatearPrecio(producto.precio)}
          </span>
          {producto.precio_anterior ? (
            <>
              <span className="sr-only">, antes </span>
              <s className="text-sm text-tinta-suave tabular-nums">
                {formatearPrecio(producto.precio_anterior)}
              </s>
              {descuento ? <span className="sr-only">, {descuento}&nbsp;% de descuento</span> : null}
            </>
          ) : null}
        </p>

        {/* Provisional: lleva al detalle hasta conectar el carrito (Día 5). */}
        <Link href={enlace} className={clasesBoton({ className: "relative z-10 mt-4 w-full" })}>
          <IconoBolsa tamano={18} />
          <span>
            Agregar<span className="@max-3xs:sr-only"> al carrito</span>
          </span>
          <span className="sr-only">: {producto.nombre}</span>
        </Link>
      </div>
    </Card>
  );
}
