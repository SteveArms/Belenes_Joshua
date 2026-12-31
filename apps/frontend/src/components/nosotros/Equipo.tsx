import { EncabezadoSeccion } from "@/components/inicio/EncabezadoSeccion";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { separarParrafos } from "@/lib/texto";
import type { Cifra, MiembroEquipo, PaginaNosotros } from "@/types/contenido";

import { FotoContenido } from "./FotoContenido";

interface PropsEquipo {
  pagina: PaginaNosotros;
  equipo: MiembroEquipo[];
  cifras: Cifra[];
}

export function Equipo({ pagina, equipo, cifras }: PropsEquipo) {
  if (equipo.length === 0) return null;
  const destacado = equipo.find((miembro) => miembro.es_destacado);
  const resto = equipo.filter((miembro) => miembro !== destacado);

  return (
    <section aria-labelledby="equipo-titulo" className="bg-linea/50 py-16 sm:py-20">
      <Container>
        <EncabezadoSeccion
          id="equipo-titulo"
          antetitulo={pagina.antetitulo_equipo}
          titulo={pagina.titulo_equipo || "Nuestro equipo"}
          descripcion={pagina.descripcion_equipo}
          alineacion="inicio"
        />
        {destacado ? <Destacado miembro={destacado} cifras={cifras} /> : null}
        {resto.length > 0 ? (
          <ul className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {resto.map((miembro) => (
              <Card as="li" key={miembro.id}>
                {miembro.imagen ? (
                  <FotoContenido
                    imagen={miembro.imagen}
                    sizes="(min-width: 1024px) 23rem, (min-width: 640px) 45vw, 100vw"
                    className="mb-5 aspect-[4/3] rounded-sm"
                  />
                ) : null}
                <Identidad miembro={miembro} />
                <Biografia miembro={miembro} className="mt-3 text-sm" />
              </Card>
            ))}
          </ul>
        ) : null}
      </Container>
    </section>
  );
}

function Destacado({ miembro, cifras }: { miembro: MiembroEquipo; cifras: Cifra[] }) {
  return (
    <Card
      as="article"
      relleno={false}
      className={`mt-10 grid grid-cols-1 ${miembro.imagen ? "lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]" : ""}`}
    >
      {miembro.imagen ? (
        <FotoContenido
          imagen={miembro.imagen}
          sizes="(min-width: 1024px) 32rem, 100vw"
          className="aspect-[4/3] lg:aspect-auto lg:min-h-96"
        />
      ) : null}
      <div className="flex flex-col justify-center p-6 sm:p-10 lg:p-14">
        <Identidad miembro={miembro} grande />
        <Biografia miembro={miembro} className="mt-5" />
        {miembro.cita ? (
          <blockquote className="mt-6 max-w-prose rounded-sm bg-crema p-5 font-serif leading-relaxed text-pretty text-tinta italic">
            <p>“{miembro.cita}”</p>
          </blockquote>
        ) : null}
        {cifras.length > 0 ? (
          <dl className="mt-8 flex flex-wrap gap-x-10 gap-y-5">
            {cifras.map((cifra) => (
              <div key={cifra.id} className="flex flex-col-reverse justify-end">
                <dt className="mt-1 max-w-40 text-xs font-medium tracking-wider text-tinta uppercase">
                  {cifra.etiqueta}
                </dt>
                <dd className="font-serif text-xl font-bold text-marino-oscuro">{cifra.valor}</dd>
              </div>
            ))}
          </dl>
        ) : null}
      </div>
    </Card>
  );
}

function Identidad({ miembro, grande = false }: { miembro: MiembroEquipo; grande?: boolean }) {
  return (
    <>
      <h3
        className={`font-serif leading-snug font-bold text-balance text-marino-oscuro ${grande ? "text-2xl sm:text-3xl" : "text-xl"}`}
      >
        {miembro.nombre}
      </h3>
      <p className="mt-1.5 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
        {miembro.cargo}
      </p>
    </>
  );
}

function Biografia({ miembro, className }: { miembro: MiembroEquipo; className: string }) {
  const parrafos = separarParrafos(miembro.biografia);
  if (parrafos.length === 0) return null;
  return (
    <div className={`flex max-w-prose flex-col gap-4 leading-relaxed text-pretty text-tinta ${className}`}>
      {parrafos.map((parrafo) => (
        <p key={parrafo}>{parrafo}</p>
      ))}
    </div>
  );
}
