import type { Metadata } from "next";

import { Badge } from "@/components/ui/Badge";
import { Button, clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { IconoBolsa, IconoDestello, IconoFlecha } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";

// Página temporal para revisar el sistema de diseño. Se eliminará antes de producción.
export const metadata: Metadata = {
  title: "Sistema de diseño · Belenes Joshua",
  robots: { index: false, follow: false },
};

// Los hex solo se muestran como texto; el color real sale de las clases (tokens de globals.css).
const COLORES = [
  { grupo: "Marca", nombre: "crema", hex: "#F8F6F0", rol: "Fondo general", clase: "bg-crema" },
  { grupo: "Marca", nombre: "marino", hex: "#224D73", rol: "Botones primarios", clase: "bg-marino" },
  { grupo: "Marca", nombre: "dorado", hex: "#B38E46", rol: "Iconos y bordes sobre blanco", clase: "bg-dorado" },
  { grupo: "Marca", nombre: "dorado-claro", hex: "#D8BC6D", rol: "Hover sobre fondos oscuros", clase: "bg-dorado-claro" },
  { grupo: "Marca", nombre: "olivo", hex: "#728258", rol: "Complementario", clase: "bg-olivo" },
  { grupo: "Tonos del diseño", nombre: "marino-oscuro", hex: "#00365B", rol: "Logo, títulos, footer", clase: "bg-marino-oscuro" },
  { grupo: "Tonos del diseño", nombre: "dorado-oscuro", hex: "#785915", rol: "Texto dorado, precios, botón secundario", clase: "bg-dorado-oscuro" },
  { grupo: "Tonos del diseño", nombre: "dorado-suave", hex: "#FFD485", rol: "Badges, títulos sobre marino", clase: "bg-dorado-suave" },
  { grupo: "Tonos del diseño", nombre: "olivo-oscuro", hex: "#414F2A", rol: "Barra de anuncios, secciones alternas", clase: "bg-olivo-oscuro" },
  { grupo: "Tonos del diseño", nombre: "olivo-suave", hex: "#D7E9B7", rol: "Badges olivo", clase: "bg-olivo-suave" },
  { grupo: "Neutros", nombre: "blanco", hex: "#FFFFFF", rol: "Superficies", clase: "bg-blanco" },
  { grupo: "Neutros", nombre: "tinta", hex: "#42474E", rol: "Texto de cuerpo", clase: "bg-tinta" },
  { grupo: "Neutros", nombre: "tinta-suave", hex: "#72777F", rol: "Placeholder, borde de inputs", clase: "bg-tinta-suave" },
  { grupo: "Neutros", nombre: "linea", hex: "#E4E2DD", rol: "Separadores", clase: "bg-linea" },
  { grupo: "Neutros", nombre: "bruma", hex: "#D3D6D5", rol: "Texto secundario sobre marino", clase: "bg-bruma" },
];

const GRUPOS = [...new Set(COLORES.map((color) => color.grupo))];

function Seccion({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <section className="border-t border-linea py-12">
      <h2 className="font-serif text-2xl leading-tight font-bold tracking-[-0.01em] text-marino-oscuro">
        {titulo}
      </h2>
      <div className="mt-6">{children}</div>
    </section>
  );
}

export default function DesignSystem() {
  return (
    <Container className="py-12">
      <p className="flex items-center gap-2 text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
        <IconoDestello tamano={12} />
        Página temporal
      </p>
      <h1 className="mt-2 font-serif text-4xl leading-tight font-bold tracking-[-0.02em] text-balance text-marino-oscuro">
        Sistema de diseño
      </h1>
      <p className="mt-3 max-w-prose text-pretty">
        Colores, tipografía y componentes base extraídos del diseño de la pantalla de inicio.
      </p>

      <div className="mt-12">
        <Seccion titulo="Colores">
          <div className="flex flex-col gap-10">
            {GRUPOS.map((grupo) => (
              <div key={grupo}>
                <h3 className="text-sm font-semibold tracking-wider text-marino-oscuro uppercase">
                  {grupo}
                </h3>
                <ul className="mt-4 grid grid-cols-[repeat(auto-fill,minmax(11rem,1fr))] gap-4">
                  {COLORES.filter((color) => color.grupo === grupo).map((color) => (
                    <li key={color.nombre}>
                      <Card relleno={false}>
                        <div className={`h-20 border-b border-linea ${color.clase}`} />
                        <div className="p-4">
                          <p className="font-semibold text-marino-oscuro">{color.nombre}</p>
                          <p className="font-mono text-sm uppercase">{color.hex}</p>
                          <p className="mt-1 text-sm leading-snug text-pretty">{color.rol}</p>
                        </div>
                      </Card>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </Seccion>

        <Seccion titulo="Tipografía">
          <div className="grid gap-8 md:grid-cols-2">
            <Card>
              <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
                Títulos · Playfair Display
              </p>
              <p className="mt-4 font-serif text-5xl leading-[1.1] font-bold tracking-[-0.02em] text-balance text-marino-oscuro">
                La Sagrada Belleza de la Navidad
              </p>
              <p className="mt-4 font-serif text-2xl leading-tight font-bold text-marino-oscuro">
                Explora Nuestras Colecciones
              </p>
              <p className="mt-4 font-serif text-3xl font-bold text-dorado-oscuro tabular-nums">
                $289.000
              </p>
            </Card>
            <Card>
              <p className="text-xs font-semibold tracking-wider text-dorado-oscuro uppercase">
                Cuerpo · Plus Jakarta Sans
              </p>
              <p className="mt-4 text-lg leading-relaxed text-pretty">
                Pesebres tallados a mano y decoración navideña con el alma de maestros artesanos.
              </p>
              <p className="mt-4 text-base leading-relaxed text-pretty">
                Texto de cuerpo (16 px). Cada pieza está concebida para transmitir paz y solemnidad.
              </p>
              <p className="mt-4 text-sm font-medium tracking-widest uppercase">
                Menú · Catálogo · Nosotros
              </p>
            </Card>
          </div>
        </Seccion>

        <Seccion titulo="Botones">
          <div className="flex flex-col gap-6">
            {(["primario", "secundario", "outline"] as const).map((variante) => (
              <div key={variante} className="flex flex-wrap items-center gap-3">
                <span className="w-28 text-sm font-semibold text-marino-oscuro">{variante}</span>
                <Button variante={variante}>Agregar al carrito</Button>
                <Button variante={variante} tamano="lg">
                  Ver catálogo completo
                  <IconoFlecha tamano={18} />
                </Button>
                <Button variante={variante} disabled>
                  No disponible
                </Button>
              </div>
            ))}
            <div className="flex flex-wrap items-center gap-3">
              <span className="w-28 text-sm font-semibold text-marino-oscuro">como enlace</span>
              <a href="/catalogo" className={clasesBoton({ variante: "primario" })}>
                Enlace con estilo de botón
              </a>
            </div>
          </div>
        </Seccion>

        <Seccion titulo="Badges">
          <div className="flex flex-wrap items-center gap-3">
            <Badge variante="dorado">
              <IconoDestello tamano={12} />
              Más vendido
            </Badge>
            <Badge variante="olivo">
              <IconoDestello tamano={12} />
              Pieza de autor
            </Badge>
            <Badge variante="marino">Pieza central</Badge>
            <Badge variante="marino">Visa</Badge>
          </div>
        </Seccion>

        <Seccion titulo="Tarjetas">
          <div className="grid grid-cols-[repeat(auto-fill,minmax(16rem,1fr))] gap-6">
            <Card as="article" relleno={false} className="flex flex-col">
              <div className="relative aspect-square bg-linea">
                <Badge variante="dorado" className="absolute start-4 top-4">
                  <IconoDestello tamano={12} />
                  Más vendido
                </Badge>
              </div>
              <div className="flex flex-1 flex-col p-5">
                <h3 className="text-lg leading-snug font-semibold text-marino-oscuro">
                  Misterio Sagrada Familia Florencia 30 cm
                </h3>
                <p className="mt-1 text-sm">Resina alabastrina policromada al óleo</p>
                <p className="mt-auto pt-6 font-serif text-3xl font-bold text-dorado-oscuro tabular-nums">
                  $289.000
                </p>
                <Button className="mt-4 w-full">
                  <IconoBolsa tamano={18} />
                  Agregar al carrito
                </Button>
              </div>
            </Card>
            <Card as="article">
              <h3 className="font-serif text-2xl leading-tight font-bold text-marino-oscuro">
                Pesebres y Nacimientos
              </h3>
              <p className="mt-2 text-pretty">
                Desde piezas clásicas hasta miniaturas de autor con rostros serenos y policromía fina.
              </p>
              <a
                href="/catalogo"
                className="mt-6 inline-flex min-h-10 items-center gap-2 text-sm font-semibold tracking-wider text-dorado-oscuro uppercase"
              >
                Explorar pesebres
                <IconoFlecha tamano={16} />
              </a>
            </Card>
          </div>
        </Seccion>

        <Seccion titulo="Campos de texto">
          <div className="grid max-w-xl gap-6">
            <Input etiqueta="Correo electrónico" type="email" placeholder="nombre@ejemplo.com" autoComplete="email" />
            <Input etiqueta="Campo deshabilitado" placeholder="No editable" disabled />
          </div>
        </Seccion>

        <Seccion titulo="Container">
          <p className="max-w-prose text-pretty">
            Ancho máximo de 1280 px con márgenes laterales de 16 px en móvil y 24 px desde 640 px.
            Esta página entera está dentro de un <code className="font-mono text-sm">Container</code>.
          </p>
          <div className="mt-4 rounded-lg border border-dashed border-dorado bg-blanco p-4 text-sm">
            Área de contenido del Container
          </div>
        </Seccion>
      </div>
    </Container>
  );
}
