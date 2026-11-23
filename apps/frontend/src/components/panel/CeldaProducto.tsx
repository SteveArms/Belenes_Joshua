import type { ReactNode } from "react";

import { IconoEmblema } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";

const TAMANOS = { sm: "size-12", md: "size-16" } as const;

/** Foto pequeña de un producto; sin foto, el emblema de la tienda. */
export function Miniatura({ url, tamano = "sm" }: { url: string | null; tamano?: keyof typeof TAMANOS }) {
  return (
    <div className={`relative shrink-0 overflow-hidden rounded-sm bg-crema ${TAMANOS[tamano]}`}>
      {url ? (
        <ImagenCloudinary
          src={url}
          alt=""
          fill
          sizes={tamano === "sm" ? "3rem" : "4rem"}
          className="object-cover outline -outline-offset-1 outline-black/10"
        />
      ) : (
        <span className="flex size-full items-center justify-center text-dorado">
          <IconoEmblema tamano={tamano === "sm" ? 20 : 24} />
        </span>
      )}
    </div>
  );
}

interface PropsCeldaProducto {
  imagen: string | null;
  /** Nombre del producto; puede ser un enlace. */
  nombre: ReactNode;
  sku?: string | null;
}

/** Miniatura, nombre y SKU en una celda de tabla. */
export function CeldaProducto({ imagen, nombre, sku }: PropsCeldaProducto) {
  return (
    <div className="flex min-w-72 items-center gap-3">
      <Miniatura url={imagen} />
      <div className="min-w-0">
        <div className="font-medium text-pretty text-marino-oscuro">{nombre}</div>
        {sku && <p className="mt-0.5 text-xs text-tinta tabular-nums [overflow-wrap:anywhere]">SKU {sku}</p>}
      </div>
    </div>
  );
}
