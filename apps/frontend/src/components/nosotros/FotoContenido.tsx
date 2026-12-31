import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import type { ImagenContenido } from "@/types/contenido";

interface PropsFotoContenido {
  imagen: ImagenContenido;
  sizes: string;
  preload?: boolean;
  /** Proporción, redondeo y posición del marco. */
  className?: string;
}

export function FotoContenido({ imagen, sizes, preload, className = "" }: PropsFotoContenido) {
  return (
    <div className={`relative overflow-hidden bg-marino-oscuro ${className}`}>
      <ImagenCloudinary
        src={imagen.url}
        alt={imagen.texto_alternativo}
        fill
        preload={preload}
        sizes={sizes}
        className="object-cover outline -outline-offset-1 outline-black/10"
      />
    </div>
  );
}
