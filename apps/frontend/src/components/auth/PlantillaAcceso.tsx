import Link from "next/link";
import type { ReactNode } from "react";

import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import {
  IconoCampana,
  IconoCamion,
  IconoCandado,
  IconoDestello,
  IconoEmblema,
  IconoEscudo,
  IconoEtiqueta,
  IconoInsignia,
  IconoUsuarioMas,
} from "@/components/ui/Iconos";

type Pestana = "login" | "registro";

const PESTANAS = [
  { id: "login", href: "/login", etiqueta: "Iniciar sesión", Icono: IconoCandado },
  { id: "registro", href: "/registro", etiqueta: "Crear cuenta", Icono: IconoUsuarioMas },
] as const;

const VENTAJAS = [
  {
    titulo: "Trazabilidad de obra",
    texto: "Registra el número de serie de cada pesebre y figura para verificar su procedencia y autoría.",
    Icono: IconoEtiqueta,
  },
  {
    titulo: "Avisos de preventa",
    texto: "Sé el primero en acceder al lanzamiento de la sagrada familia y los reyes magos de temporada.",
    Icono: IconoCampana,
  },
  {
    titulo: "Embalaje acolchado",
    texto: "Seguimiento en tiempo real de envíos en cajas de madera tratada y amortiguación de lino.",
    Icono: IconoCamion,
  },
];

interface PropsPlantillaAcceso {
  activa: Pestana;
  titulo: string;
  descripcion: string;
  children: ReactNode;
  /** Caja inferior que invita a la otra pestaña. */
  pie: { pregunta: string; texto: string; accion: string; href: string };
}

export function PlantillaAcceso({ activa, titulo, descripcion, children, pie }: PropsPlantillaAcceso) {
  return (
    <Container className="py-10 sm:py-14">
      <p className="flex items-center justify-center gap-3 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
        <IconoDestello tamano={12} />
        Portal privado de coleccionistas
        <IconoDestello tamano={12} />
      </p>

      <Card relleno={false} className="mx-auto mt-6 max-w-lg px-5 py-8 sm:px-10 sm:py-10">
        <div className="flex flex-col items-center gap-3">
          <span className="inline-flex size-14 items-center justify-center rounded-lg bg-crema text-dorado-oscuro shadow-tarjeta">
            <IconoEmblema tamano={28} />
          </span>
          <p className="text-xs font-semibold tracking-wider text-marino-oscuro uppercase">
            Taller artesanal · Est. 1990
          </p>
        </div>

        <nav aria-label="Acceso a tu cuenta" className="mt-8">
          <ul className="grid grid-cols-2 gap-1 rounded-lg bg-crema p-1">
            {PESTANAS.map(({ id, href, etiqueta, Icono }) => {
              const actual = id === activa;
              return (
                <li key={id}>
                  <Link
                    href={href}
                    aria-current={actual ? "page" : undefined}
                    className={`flex min-h-10 items-center justify-center gap-2 rounded-sm px-2 text-xs font-semibold tracking-wider uppercase transition-colors duration-150 sm:text-sm ${
                      actual
                        ? "bg-blanco text-marino-oscuro shadow-tarjeta"
                        : "text-tinta hover:text-marino-oscuro"
                    }`}
                  >
                    <Icono tamano={16} className="shrink-0" />
                    {etiqueta}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="mt-8 text-center">
          <h1 className="font-serif text-3xl leading-tight font-bold tracking-[-0.01em] text-balance text-marino-oscuro">
            {titulo}
          </h1>
          <p className="mt-3 text-pretty text-tinta">{descripcion}</p>
        </div>

        <div className="mt-8">{children}</div>

        <div className="mt-8 flex flex-col gap-4 rounded-lg bg-crema p-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-semibold text-marino-oscuro">{pie.pregunta}</p>
            <p className="mt-1 text-sm text-pretty text-tinta">{pie.texto}</p>
          </div>
          <Link
            href={pie.href}
            className="inline-flex min-h-10 shrink-0 items-center justify-center rounded-sm bg-linea px-4 text-xs font-semibold tracking-wider whitespace-nowrap text-dorado-oscuro uppercase transition-colors duration-150 hover:bg-dorado-suave"
          >
            {pie.accion}
          </Link>
        </div>
      </Card>

      <ul className="mt-6 flex flex-col items-center justify-center gap-x-4 gap-y-2 text-sm text-tinta sm:flex-row">
        <li className="flex items-center gap-2">
          <IconoEscudo tamano={16} className="text-dorado-oscuro" />
          Protección de datos garantizada
        </li>
        <li aria-hidden className="hidden size-1 rounded-full bg-dorado sm:block" />
        <li className="flex items-center gap-2">
          <IconoInsignia tamano={16} className="text-dorado-oscuro" />
          Taller de imaginería registrado desde 1990
        </li>
      </ul>

      <ul className="mx-auto mt-14 grid max-w-4xl gap-4 md:grid-cols-3">
        {VENTAJAS.map(({ titulo: tituloVentaja, texto, Icono }) => (
          <li key={tituloVentaja}>
            <Card relleno={false} className="flex h-full gap-4 p-5">
              <span className="inline-flex size-9 shrink-0 items-center justify-center rounded-md bg-dorado-suave/40 text-dorado-oscuro">
                <Icono tamano={18} />
              </span>
              <div>
                <h2 className="font-medium text-marino-oscuro">{tituloVentaja}</h2>
                <p className="mt-1 text-sm text-pretty text-tinta">{texto}</p>
              </div>
            </Card>
          </li>
        ))}
      </ul>
    </Container>
  );
}
