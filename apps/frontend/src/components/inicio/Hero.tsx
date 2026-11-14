import Link from "next/link";

import { Badge } from "@/components/ui/Badge";
import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { IconoCasa, IconoFlecha, IconoSello } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";

const ANTETITULO = "Taller artesanal en Arequipa • Temporada 2026";
const TITULO = "Pesebres Navideños Artesanales de Diferentes Tamaños y Precios";
const SUBTITULO =
  "Casitas y estructuras arquitectónicas para el nacimiento confeccionadas a mano con realismo en poliestireno de alta densidad. Diseñadas a la medida exacta de tu sagrada familia y misterios.";
const TEXTO_BOTON = "Ver catálogo de pesebres";

const CIFRAS = [
  { valor: "+500", etiqueta: "Casas navideñas armadas", color: "text-marino-oscuro" },
  { valor: "100%", etiqueta: "Acabado artesanal", color: "text-dorado-oscuro" },
  { valor: "Arequipa", etiqueta: "Envíos a todo el Perú", color: "text-olivo-oscuro" },
] as const;

// Placeholder: sustituir por la foto real del pesebre.
const FOTO = {
  src: "belenes-joshua/base/hero-pesebre",
  alt: "Pesebre artesanal con la Sagrada Familia iluminado con luces cálidas",
  sello: "Hecho a mano en Arequipa",
  titulo: "Portal Rústico Tradicional",
  descripcion: "Texturas sillar y vigas policromadas al óleo",
  anio: "2026",
};

export function Hero() {
  return (
    <section aria-labelledby="hero-titulo">
      <Container className="grid grid-cols-1 items-center gap-12 pt-8 pb-12 sm:pt-10 sm:pb-16 lg:grid-cols-[minmax(0,1fr)_minmax(0,28rem)] lg:gap-16 lg:pt-12 lg:pb-20">
        <div>
          <p className="inline-flex items-center gap-2 rounded-full border border-linea bg-blanco px-3.5 py-1.5 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
            <IconoSello tamano={14} className="shrink-0 text-dorado" />
            {ANTETITULO}
          </p>

          <h1
            id="hero-titulo"
            className="mt-6 font-serif text-4xl leading-[1.1] font-bold tracking-[-0.015em] text-balance text-marino-oscuro sm:text-5xl lg:text-[2.75rem]"
          >
            {TITULO}
          </h1>

          <div aria-hidden className="mt-6 flex items-center gap-3">
            <span className="h-px w-12 bg-dorado" />
            <span className="flex gap-1.5">
              <span className="size-1 rounded-full bg-dorado" />
              <span className="size-1 rounded-full bg-dorado" />
              <span className="size-1 rounded-full bg-dorado" />
            </span>
            <span className="h-px w-24 bg-linea" />
          </div>

          <p className="mt-6 max-w-xl text-base leading-relaxed text-pretty text-tinta sm:text-lg">
            {SUBTITULO}
          </p>

          <Link href="/catalogo" className={clasesBoton({ tamano: "lg", className: "mt-8" })}>
            {TEXTO_BOTON}
            <IconoFlecha tamano={18} className="rtl:-scale-x-100" />
          </Link>

          <ul className="mt-10 grid max-w-2xl grid-cols-3 divide-x divide-linea border-t border-linea pt-8">
            {CIFRAS.map((cifra) => (
              <li key={cifra.etiqueta} className="px-3 first:ps-0 sm:px-6">
                <p className={`font-serif text-xl leading-tight font-medium sm:text-3xl ${cifra.color}`}>
                  {cifra.valor}
                </p>
                <p className="mt-1 text-xs font-semibold tracking-wider text-tinta uppercase">
                  {cifra.etiqueta}
                </p>
              </li>
            ))}
          </ul>
        </div>

        <figure className="relative mx-auto w-full max-w-xl lg:max-w-none">
          <div className="relative aspect-[20/19] overflow-hidden rounded-[1.25rem] bg-marino-oscuro shadow-tarjeta">
            <ImagenCloudinary
                            src={FOTO.src}
              alt={FOTO.alt}
              fill
              preload
              sizes="(min-width: 1024px) 28rem, (min-width: 640px) 36rem, 100vw"
              className="object-cover outline -outline-offset-1 outline-black/10"
            />
          </div>

          <span className="absolute end-4 top-4 inline-flex items-center gap-1.5 rounded-full bg-marino px-3 py-1.5 text-xs font-semibold text-blanco">
            <IconoSello tamano={14} />
            {FOTO.sello}
          </span>

          <figcaption className="absolute inset-x-3 bottom-3 flex items-center gap-3 rounded-lg bg-blanco p-3 shadow-tarjeta sm:p-4">
            <span className="flex size-10 shrink-0 items-center justify-center rounded-md bg-crema text-dorado-oscuro">
              <IconoCasa tamano={20} />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block font-serif text-base leading-snug font-bold text-marino-oscuro">
                {FOTO.titulo}
              </span>
              <span className="block text-xs leading-normal text-tinta">{FOTO.descripcion}</span>
            </span>
            <Badge className="shrink-0 tabular-nums">{FOTO.anio}</Badge>
          </figcaption>
        </figure>
      </Container>
    </section>
  );
}
