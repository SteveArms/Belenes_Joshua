import { EncabezadoSeccion } from "@/components/inicio/EncabezadoSeccion";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import type { PaginaNosotros, PasoProceso } from "@/types/contenido";

import { FotoContenido } from "./FotoContenido";

const COLUMNAS: Record<number, string> = {
  1: "mx-auto max-w-md",
  2: "mx-auto max-w-3xl sm:grid-cols-2",
  3: "sm:grid-cols-2 lg:grid-cols-3",
  4: "sm:grid-cols-2 lg:grid-cols-4",
};

export function ProcesoArtesanal({ pagina, pasos }: { pagina: PaginaNosotros; pasos: PasoProceso[] }) {
  if (pasos.length === 0) return null;
  const columnas = COLUMNAS[pasos.length] ?? COLUMNAS[pasos.length % 4 === 0 ? 4 : 3];

  return (
    <section aria-labelledby="proceso-titulo" className="bg-linea/40 py-16 sm:py-20">
      <Container>
        <EncabezadoSeccion
          id="proceso-titulo"
          antetitulo={pagina.antetitulo_proceso}
          titulo={pagina.titulo_proceso || "Nuestro proceso"}
          descripcion={pagina.descripcion_proceso}
        />
        <ol className={`mt-12 grid gap-6 ${columnas}`}>
          {pasos.map((paso, indice) => (
            <Card as="li" key={paso.id} className="relative">
              {paso.imagen ? (
                <FotoContenido
                  imagen={paso.imagen}
                  sizes="(min-width: 1024px) 17rem, (min-width: 640px) 45vw, 100vw"
                  className="mb-5 aspect-[5/4] rounded-sm"
                />
              ) : null}
              <span
                aria-hidden
                className={`inline-flex rounded-sm bg-marino-oscuro px-2.5 py-1 text-xs font-bold text-blanco tabular-nums ${
                  paso.imagen ? "absolute start-9 top-9" : "mb-4"
                }`}
              >
                {String(indice + 1).padStart(2, "0")}
              </span>
              {paso.antetitulo ? (
                <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
                  {paso.antetitulo}
                </p>
              ) : null}
              <h3 className="mt-1 font-serif text-xl leading-snug font-bold text-balance text-marino-oscuro">
                {paso.titulo}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-pretty text-tinta">{paso.descripcion}</p>
            </Card>
          ))}
        </ol>
      </Container>
    </section>
  );
}
