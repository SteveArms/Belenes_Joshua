import Link from "next/link";

import { Card } from "@/components/ui/Card";
import { IconoEmblema, IconoFlecha } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import type { Categoria } from "@/types/catalogo";

interface PropsTarjetaCategoria {
  categoria: Categoria;
  nivelTitulo?: "h2" | "h3";
}

export function TarjetaCategoria({ categoria, nivelTitulo = "h3" }: PropsTarjetaCategoria) {
  const Titulo = nivelTitulo;

  return (
    <Card
      as={Link}
      href={{ pathname: "/catalogo", query: { categoria: categoria.slug } }}
      relleno={false}
      className="group flex size-full flex-col focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-marino"
    >
      <div className="relative aspect-[3/2] bg-crema">
        {categoria.imagen ? (
          // Decorativa: el nombre de la categoría ya está en el texto del enlace.
          <ImagenCloudinary
                        src={categoria.imagen}
            alt=""
            fill
            sizes="(min-width: 1024px) 20vw, (min-width: 768px) 33vw, 50vw"
            className="object-cover outline -outline-offset-1 outline-black/10"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-dorado">
            <IconoEmblema tamano={40} />
          </div>
        )}
      </div>
      <div className="flex items-center justify-between gap-2 p-4 sm:gap-3 sm:p-5">
        <Titulo className="font-serif text-base leading-snug font-bold text-balance text-marino-oscuro underline-offset-4 group-hover:underline sm:text-lg">
          {categoria.nombre}
        </Titulo>
        <IconoFlecha tamano={18} className="shrink-0 text-dorado-oscuro rtl:-scale-x-100" />
      </div>
    </Card>
  );
}
