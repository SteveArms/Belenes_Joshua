import { Heart } from "lucide-react";

import { EncabezadoSeccion } from "@/components/inicio/EncabezadoSeccion";
import { Container } from "@/components/ui/Container";
import { numeroRomano, separarParrafos } from "@/lib/texto";
import type { PaginaNosotros, ValorMarca } from "@/types/contenido";

import { IconoContenido } from "./IconoContenido";

export function Valores({ pagina, valores }: { pagina: PaginaNosotros; valores: ValorMarca[] }) {
  const textos = [
    { titulo: "Nuestra misión", parrafos: separarParrafos(pagina.mision) },
    { titulo: "Nuestra visión", parrafos: separarParrafos(pagina.vision) },
  ].filter(({ parrafos }) => parrafos.length > 0);
  const { titulo_compromiso: compromiso, texto_compromiso: textoCompromiso } = pagina;
  if (valores.length === 0 && textos.length === 0 && !textoCompromiso) return null;

  return (
    <section aria-labelledby="valores-titulo" className="py-16 sm:py-20">
      <Container
        className={`grid grid-cols-1 items-center gap-10 lg:gap-16 ${
          valores.length > 0 ? "lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]" : ""
        }`}
      >
        <div>
          <EncabezadoSeccion
            id="valores-titulo"
            antetitulo={pagina.antetitulo_valores}
            titulo={pagina.titulo_valores || "Nuestros valores"}
            alineacion="inicio"
          />
          {textos.map(({ titulo, parrafos }) => (
            <div key={titulo} className="mt-6 max-w-prose">
              <h3 className="font-semibold text-marino-oscuro">{titulo}</h3>
              {parrafos.map((parrafo) => (
                <p key={parrafo} className="mt-1.5 leading-relaxed text-pretty text-tinta">
                  {parrafo}
                </p>
              ))}
            </div>
          ))}
          {textoCompromiso ? (
            <div className="mt-8 flex max-w-prose gap-4 rounded-lg bg-olivo-suave/40 p-5">
              <Heart aria-hidden size={22} strokeWidth={1.75} className="mt-0.5 shrink-0 text-olivo-oscuro" />
              <div>
                {compromiso ? <h3 className="font-semibold text-marino-oscuro">{compromiso}</h3> : null}
                <p className="mt-1 text-sm leading-relaxed text-pretty text-tinta">{textoCompromiso}</p>
              </div>
            </div>
          ) : null}
        </div>

        {valores.length > 0 ? (
          <ul className={`grid gap-6 ${valores.length > 1 ? "sm:grid-cols-2" : ""}`}>
            {valores.map((valor, indice) => (
              <li key={valor.id} className="rounded-lg bg-linea/40 p-6 sm:p-8">
                <span
                  aria-hidden
                  className="flex size-10 items-center justify-center rounded-md bg-dorado-suave/50 font-serif font-bold text-dorado-oscuro"
                >
                  {valor.icono ? <IconoContenido nombre={valor.icono} /> : numeroRomano(indice + 1)}
                </span>
                <h3 className="mt-5 font-serif text-xl leading-snug font-bold text-balance text-marino-oscuro">
                  {valor.titulo}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-pretty text-tinta">{valor.descripcion}</p>
              </li>
            ))}
          </ul>
        ) : null}
      </Container>
    </section>
  );
}
