import { EncabezadoSeccion } from "@/components/inicio/EncabezadoSeccion";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { IconoCasa } from "@/components/ui/Iconos";
import { separarParrafos } from "@/lib/texto";
import type { Cifra, MaterialTecnica, PaginaNosotros } from "@/types/contenido";

import { FotoContenido } from "./FotoContenido";
import { IconoContenido } from "./IconoContenido";

interface PropsHistoria {
  pagina: PaginaNosotros;
  datos: Cifra[];
  materiales: MaterialTecnica[];
}

export function Historia({ pagina, datos, materiales }: PropsHistoria) {
  const parrafos = separarParrafos(pagina.texto_historia);
  const hayTexto = parrafos.length > 0 || datos.length > 0;
  if (!hayTexto && materiales.length === 0) return null;

  return (
    <section aria-labelledby="historia-titulo" className="py-16 sm:py-20">
      <Container>
        <EncabezadoSeccion
          id="historia-titulo"
          antetitulo={pagina.antetitulo_historia}
          titulo={pagina.titulo_historia || "Nuestra historia"}
          alineacion="inicio"
        />
        <div
          className={`mt-10 grid grid-cols-1 gap-6 ${
            hayTexto && materiales.length > 0 ? "lg:grid-cols-2" : ""
          }`}
        >
          {hayTexto ? (
            <div className="flex flex-col rounded-lg bg-linea/40 p-6 sm:p-10">
              <span className="flex size-12 items-center justify-center rounded-sm bg-olivo-oscuro text-blanco">
                <IconoCasa tamano={22} />
              </span>
              {pagina.subtitulo_historia ? (
                <h3 className="mt-6 font-serif text-2xl leading-snug font-bold text-balance text-marino-oscuro">
                  {pagina.subtitulo_historia}
                </h3>
              ) : null}
              <div className="mt-4 flex max-w-prose flex-col gap-4 leading-relaxed text-pretty text-tinta">
                {parrafos.map((parrafo) => (
                  <p key={parrafo}>{parrafo}</p>
                ))}
              </div>
              {datos.length > 0 ? <DatosHistoria datos={datos} /> : null}
            </div>
          ) : null}
          {materiales.length > 0 ? <Materiales materiales={materiales} /> : null}
        </div>
      </Container>
    </section>
  );
}

function DatosHistoria({ datos }: { datos: Cifra[] }) {
  return (
    <dl className="mt-auto grid gap-x-6 gap-y-5 pt-10 sm:grid-cols-3">
      {datos.map((dato) => (
        <div key={dato.id}>
          <dt className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
            {dato.etiqueta}
          </dt>
          <dd className="mt-1 font-serif text-lg leading-snug font-bold text-balance text-marino-oscuro">
            {dato.valor}
          </dd>
        </div>
      ))}
    </dl>
  );
}

/** Las tarjetas con foto ocupan todo el ancho; las demás van de dos en dos. */
function Materiales({ materiales }: { materiales: MaterialTecnica[] }) {
  const sinFoto = materiales.filter((material) => !material.imagen);
  const ultimaSuelta = sinFoto.length % 2 === 1 ? sinFoto.at(-1)?.id : null;

  return (
    <ul className="grid gap-6 sm:grid-cols-2">
      {materiales.map((material) => {
        const { imagen, icono } = material;
        const ancha = imagen !== null || material.id === ultimaSuelta;
        return (
          <Card
            as="li"
            key={material.id}
            className={`${ancha ? "sm:col-span-2" : ""} ${
              imagen ? "grid items-center gap-6 sm:grid-cols-[2fr_3fr]" : ""
            }`}
          >
            {imagen ? (
              <FotoContenido
                imagen={imagen}
                sizes="(min-width: 1024px) 14rem, (min-width: 640px) 40vw, 100vw"
                className="aspect-[4/3] rounded-sm"
              />
            ) : null}
            <div className="min-w-0">
              {!imagen && icono ? (
                <span className="mb-4 block text-dorado-oscuro">
                  <IconoContenido nombre={icono} tamano={28} />
                </span>
              ) : null}
              {material.antetitulo ? (
                <p className="mb-1.5 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
                  {material.antetitulo}
                </p>
              ) : null}
              <h3 className="font-serif text-xl leading-snug font-bold text-balance text-marino-oscuro">
                {material.titulo}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-pretty text-tinta">
                {material.descripcion}
              </p>
            </div>
          </Card>
        );
      })}
    </ul>
  );
}
