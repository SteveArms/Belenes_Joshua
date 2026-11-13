import { Package, Ruler, ShieldCheck, Sparkle, Truck } from "lucide-react";

import { Container } from "@/components/ui/Container";

const ANTETITULO = "Calidad artesanal desde Arequipa";
const TITULO = "Garantía y Confianza de Nuestro Taller";
const SUBTITULO =
  "Cada casita y pesebre se embala con esmero para resistir el viaje intacto a cualquier rincón del Perú.";

const BENEFICIOS = [
  {
    icono: Package,
    titulo: "Embalaje Acolchado Especial",
    descripcion:
      "Cajas reforzadas con protección acolchada diseñada para resguardar aristas y texturas en envíos a provincias.",
  },
  {
    icono: Ruler,
    titulo: "Escalas a Medida",
    descripcion:
      "Proporciones estudiadas para albergar figuras de nacimiento de 10 cm, 15 cm, 20 cm o 30 cm con armonía visual.",
  },
  {
    icono: Truck,
    titulo: "Taller en Arequipa",
    descripcion:
      "Creación artesanal con despacho diario a Lima y provincias a través de Olva Courier, Shalom y agencias de carga.",
  },
  {
    icono: ShieldCheck,
    titulo: "Poliestireno de Calidad",
    descripcion:
      "Estructuras livianas, no inflamables, libres de moho y sumamente duraderas para acompañar a tu familia por navidades.",
  },
];

export function Beneficios() {
  return (
    <section aria-labelledby="beneficios-titulo" className="bg-olivo-oscuro py-16 sm:py-20">
      <Container>
        <div className="mx-auto max-w-2xl text-center">
          <p className="flex items-center justify-center gap-2 text-xs font-semibold tracking-[0.2em] text-dorado-suave uppercase">
            <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} />
            {ANTETITULO}
            <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} />
          </p>
          <h2
            id="beneficios-titulo"
            className="mt-3 font-serif text-3xl leading-tight font-bold tracking-[-0.01em] text-balance text-blanco sm:text-4xl"
          >
            {TITULO}
          </h2>
          <p className="mx-auto mt-3 max-w-md text-pretty text-bruma">{SUBTITULO}</p>
        </div>

        <ul className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {BENEFICIOS.map(({ icono: Icono, titulo, descripcion }) => (
            <li
              key={titulo}
              className="rounded-lg border border-blanco/10 bg-blanco/5 px-6 py-8 text-center"
            >
              <span className="mx-auto flex size-12 items-center justify-center rounded-full bg-dorado/25 text-dorado-claro">
                <Icono aria-hidden size={22} strokeWidth={1.75} />
              </span>
              <h3 className="mt-4 font-serif text-lg leading-snug font-bold text-balance text-blanco">
                {titulo}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-pretty text-bruma">{descripcion}</p>
            </li>
          ))}
        </ul>
      </Container>
    </section>
  );
}
