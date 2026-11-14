import {
  Archive,
  Ban,
  Brush,
  Droplets,
  Feather,
  Grid3x3,
  Hammer,
  Ruler,
  Store,
} from "lucide-react";
import Link from "next/link";

import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

const ANTETITULO = "Innovación & fidelidad estructural";
const TITULO = "Arquitectura Navideña en Poliestireno de Alta Densidad";
const DESCRIPCION =
  "Nuestros pesebres y estructuras arquitectónicas están elaborados exclusivamente con poliestireno de alta densidad de grado arquitectónico. Este noble material permite moldear texturas realistas de sillar, piedra andina, adobe y madera envejecida, logrando piezas de gran realismo pero sumamente livianas y fáciles de trasladar.";

const CARACTERISTICAS = [
  {
    icono: Feather,
    titulo: "Ultraligereza y Fácil Manejo",
    descripcion: "Sin peso excesivo; ideal para repisas, muebles finos y mesas familiares.",
  },
  {
    icono: Grid3x3,
    titulo: "Texturas de Sillar y Piedra",
    descripcion: "Tallado a mano en bajorrelieve con acabados de estuco y policromía mate.",
  },
  {
    icono: Droplets,
    titulo: "Resistencia a la Humedad",
    descripcion: "Material inerte que no se apolilla ni se deforma con el paso de los años.",
  },
  {
    icono: Ruler,
    titulo: "Escalas para tus Misterios",
    descripcion: "Dimensiones milimétricas para acoger imágenes de 10 cm hasta 35 cm.",
  },
];

const CUIDADOS = {
  titulo: "Cuidado y Mantenimiento",
  subtitulo: "Recomendaciones del maestro artesano",
  consejos: [
    {
      icono: Brush,
      titulo: "Limpieza suave en seco:",
      texto: "utiliza únicamente una brocha suave o plumero para retirar el polvillo de las hendiduras y relieves.",
    },
    {
      icono: Ban,
      titulo: "Sin solventes ni líquidos:",
      texto: "no apliques agua directa ni alcohol, para preservar intacta la pátina artesanal mate.",
    },
    {
      icono: Archive,
      titulo: "Guardado en caja protectora:",
      texto: "al concluir la bajada de Reyes, guárdalo envuelto en papel en un lugar seco y fresco.",
    },
  ],
  boton: { texto: "Explorar pesebres disponibles", href: "/catalogo?categoria=pesebres" },
};

export function Material() {
  return (
    // Sin padding superior: el Hero ya deja el espacio que separa ambas secciones en el diseño.
    <section aria-labelledby="material-titulo" className="pb-10 sm:pb-12">
      <Container>
        <div className="grid grid-cols-1 gap-10 rounded-2xl border border-linea bg-blanco/60 luz-vela p-6 sm:p-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,24rem)] lg:gap-12 lg:p-12">
          <div>
            <EncabezadoSeccion
              id="material-titulo"
              antetitulo={ANTETITULO}
              titulo={TITULO}
              alineacion="inicio"
            />
            <p className="mt-5 max-w-2xl leading-relaxed text-pretty text-tinta">{DESCRIPCION}</p>

            <ul className="mt-8 grid gap-4 sm:grid-cols-2">
              {CARACTERISTICAS.map(({ icono: Icono, titulo, descripcion }) => (
                <li
                  key={titulo}
                  className="flex gap-3 rounded-lg border border-linea bg-blanco p-4"
                >
                  <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-crema text-dorado-oscuro">
                    <Icono aria-hidden size={18} strokeWidth={1.75} />
                  </span>
                  <span>
                    <span className="block text-sm font-semibold text-marino-oscuro">{titulo}</span>
                    <span className="mt-1 block text-xs leading-relaxed text-tinta">
                      {descripcion}
                    </span>
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <aside
            aria-labelledby="cuidados-titulo"
            className="self-center rounded-xl border border-transparent bg-blanco p-6 shadow-tarjeta"
          >
            <div className="flex items-center gap-3 border-b border-linea pb-5">
              <span className="flex size-11 shrink-0 items-center justify-center rounded-full bg-crema text-dorado-oscuro">
                <Hammer aria-hidden size={20} strokeWidth={1.75} />
              </span>
              <div>
                <h3
                  id="cuidados-titulo"
                  className="font-serif text-lg leading-snug font-bold text-marino-oscuro"
                >
                  {CUIDADOS.titulo}
                </h3>
                <p className="text-xs text-tinta">{CUIDADOS.subtitulo}</p>
              </div>
            </div>

            <ul className="mt-5 flex flex-col gap-4">
              {CUIDADOS.consejos.map(({ icono: Icono, titulo, texto }) => (
                <li key={titulo} className="flex gap-3 text-xs leading-relaxed text-tinta">
                  <Icono
                    aria-hidden
                    size={16}
                    strokeWidth={1.75}
                    className="mt-0.5 shrink-0 text-dorado-oscuro"
                  />
                  <p>
                    <strong className="font-semibold text-marino-oscuro">{titulo}</strong> {texto}
                  </p>
                </li>
              ))}
            </ul>

            <Link
              href={CUIDADOS.boton.href}
              className={clasesBoton({ variante: "secundario", tamano: "sm", className: "mt-6 w-full" })}
            >
              <Store aria-hidden size={18} strokeWidth={1.75} />
              {CUIDADOS.boton.texto}
            </Link>
          </aside>
        </div>
      </Container>
    </section>
  );
}
