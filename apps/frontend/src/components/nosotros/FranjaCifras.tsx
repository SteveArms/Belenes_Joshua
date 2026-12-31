import { Container } from "@/components/ui/Container";
import type { Cifra } from "@/types/contenido";

const COLUMNAS: Record<number, string> = {
  1: "",
  2: "grid-cols-2",
  3: "sm:grid-cols-3",
  4: "grid-cols-2 lg:grid-cols-4",
};

export function FranjaCifras({ cifras }: { cifras: Cifra[] }) {
  if (cifras.length === 0) return null;
  const columnas = COLUMNAS[cifras.length] ?? "grid-cols-2 lg:grid-cols-4";

  return (
    <section aria-labelledby="cifras-titulo" className="bg-marino-oscuro py-12 sm:py-16">
      <Container>
        <h2 id="cifras-titulo" className="sr-only">
          El taller en cifras
        </h2>
        <ul className={`grid gap-x-6 gap-y-10 lg:gap-x-0 lg:divide-x lg:divide-blanco/15 ${columnas}`}>
          {cifras.map((cifra) => (
            <li key={cifra.id} className="text-center lg:px-6">
              <p className="font-serif text-2xl leading-tight font-bold text-dorado-suave sm:text-4xl">
                {cifra.valor}
              </p>
              <p className="mt-2 font-serif text-base leading-snug font-bold text-balance text-blanco">
                {cifra.etiqueta}
              </p>
              {cifra.descripcion ? (
                <p className="mx-auto mt-1.5 max-w-60 text-sm leading-normal text-pretty text-bruma">
                  {cifra.descripcion}
                </p>
              ) : null}
            </li>
          ))}
        </ul>
      </Container>
    </section>
  );
}
