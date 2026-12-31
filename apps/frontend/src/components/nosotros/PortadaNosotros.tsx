import Link from "next/link";

import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { IconoFlecha, IconoSello } from "@/components/ui/Iconos";
import type { PaginaNosotros } from "@/types/contenido";

import { FotoContenido } from "./FotoContenido";

export function PortadaNosotros({ pagina }: { pagina: PaginaNosotros }) {
  const { imagen_portada: imagen, cita_destacada: cita } = pagina;

  return (
    <section aria-labelledby="nosotros-titulo" className="diagonal-marino">
      <Container
        className={`grid grid-cols-1 items-center gap-10 py-12 sm:py-16 lg:gap-16 lg:py-20 ${
          imagen ? "lg:grid-cols-[minmax(0,1fr)_minmax(0,30rem)]" : ""
        }`}
      >
        <div>
          {pagina.antetitulo ? (
            <p className="flex items-center gap-3 text-xs font-semibold tracking-[0.16em] text-dorado-suave uppercase">
              <span aria-hidden className="h-px w-10 shrink-0 bg-dorado-suave" />
              {pagina.antetitulo}
            </p>
          ) : null}
          <h1
            id="nosotros-titulo"
            className="mt-5 max-w-2xl font-serif text-4xl leading-[1.15] font-bold tracking-[-0.01em] text-balance text-blanco sm:text-5xl"
          >
            {pagina.titulo}
          </h1>
          {pagina.subtitulo ? (
            <p className="mt-6 max-w-xl leading-relaxed text-pretty text-crema sm:text-lg">
              {pagina.subtitulo}
            </p>
          ) : null}
          <div className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-4">
            <Link
              href="/contacto"
              className={clasesBoton({ variante: "secundario", tamano: "lg" })}
            >
              Visitar el taller
              <IconoFlecha tamano={18} className="rtl:-scale-x-100" />
            </Link>
            <p className="flex items-center gap-2 text-xs font-semibold tracking-wider text-crema uppercase">
              <IconoSello tamano={20} className="shrink-0 text-dorado-suave" />
              Productos hechos a mano
            </p>
          </div>
        </div>

        {imagen ? (
          <div className="relative mx-auto w-full max-w-xl lg:max-w-none">
            <FotoContenido
              imagen={imagen}
              preload
              sizes="(min-width: 1024px) 30rem, (min-width: 640px) 36rem, 100vw"
              className="aspect-square rounded-lg shadow-flotante sm:aspect-[20/19]"
            />
            {cita ? <Cita texto={cita} autor={pagina.autor_cita} className="absolute inset-x-4 bottom-4 sm:inset-x-6 sm:bottom-6" /> : null}
          </div>
        ) : null}
        {!imagen && cita ? <Cita texto={cita} autor={pagina.autor_cita} className="max-w-2xl" /> : null}
      </Container>
    </section>
  );
}

function Cita({ texto, autor, className }: { texto: string; autor: string; className: string }) {
  return (
    <figure className={`rounded-sm bg-marino-oscuro/95 p-4 sm:p-5 ${className}`}>
      <blockquote className="font-serif text-base leading-snug text-pretty text-blanco italic sm:text-lg">
        <p>“{texto}”</p>
      </blockquote>
      {autor ? (
        <figcaption className="mt-2 text-xs font-semibold tracking-wider text-dorado-suave uppercase">
          — {autor}
        </figcaption>
      ) : null}
    </figure>
  );
}
