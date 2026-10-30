import Link from "next/link";

import { Badge } from "@/components/ui/Badge";
import { Container } from "@/components/ui/Container";
import { IconoSello } from "@/components/ui/Iconos";

import { FormularioBoletin } from "./FormularioBoletin";

const COLUMNAS = [
  {
    titulo: "Colecciones",
    enlaces: [
      { href: "/", etiqueta: "Inicio" },
      { href: "/catalogo", etiqueta: "Catálogo completo" },
      { href: "/catalogo/nacimientos", etiqueta: "Nacimientos exclusivos" },
      { href: "/catalogo/arboles", etiqueta: "Árboles & decoración" },
      { href: "/guia-de-cuidado", etiqueta: "Guía de cuidado" },
    ],
  },
  {
    titulo: "Atención al cliente",
    enlaces: [
      { href: "/preguntas-frecuentes", etiqueta: "Preguntas frecuentes" },
      { href: "/envios-y-devoluciones", etiqueta: "Envíos & devoluciones" },
      { href: "/garantia", etiqueta: "Garantía de piezas" },
      { href: "/nosotros", etiqueta: "Sobre el taller" },
      { href: "/contacto", etiqueta: "Contacto directo" },
    ],
  },
];

const METODOS_PAGO = ["Visa", "Mastercard", "PSE", "Mercado Pago"];

const LEGALES = [
  { href: "/privacidad", etiqueta: "Privacidad" },
  { href: "/terminos", etiqueta: "Términos & condiciones" },
  { href: "/taller-de-restauracion", etiqueta: "Taller de restauración" },
];

const claseTituloColumna = "font-serif text-lg leading-snug font-bold text-dorado-suave uppercase";
const claseEnlace = "text-sm text-crema transition-colors duration-150 hover:text-dorado-claro";

export function Footer() {
  return (
    <footer className="bg-marino-oscuro text-bruma">
      <Container className="grid gap-10 pt-12 pb-10 sm:grid-cols-2 lg:grid-cols-12 lg:gap-8">
        <div className="sm:col-span-2 lg:col-span-4">
          <Link href="/" className="inline-block font-serif text-2xl font-bold text-crema">
            Belenes Joshua
          </Link>
          <p className="mt-4 max-w-md text-base leading-relaxed text-pretty">
            Preservando la tradición del pesebre y la Navidad con devoción artesanal, maderas nobles
            y diseño sacro contemporáneo de calidad generacional.
          </p>
          <p className="mt-6 flex items-center gap-2 text-xs font-bold tracking-wider text-dorado-suave uppercase">
            <IconoSello tamano={18} className="shrink-0" />
            Certificado de autenticidad artesanal
          </p>
        </div>

        {COLUMNAS.map((columna) => (
          <nav key={columna.titulo} aria-label={columna.titulo} className="lg:col-span-2">
            <h2 className={claseTituloColumna}>{columna.titulo}</h2>
            <ul className="mt-4 flex flex-col gap-2.5">
              {columna.enlaces.map((enlace) => (
                <li key={enlace.href}>
                  <Link href={enlace.href} className={claseEnlace}>
                    {enlace.etiqueta}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        ))}

        <div className="sm:col-span-2 lg:col-span-4">
          <h2 className={claseTituloColumna}>Tradición en tu hogar</h2>
          <p className="mt-4 text-sm leading-relaxed text-pretty">
            Suscríbete para recibir anuncios de nuevas creaciones limitadas, relatos de imaginería y
            acceso anticipado de temporada.
          </p>
          <div className="mt-5">
            <FormularioBoletin />
          </div>
          <h3 className="mt-6 text-xs font-semibold tracking-wider uppercase">
            Pagos seguros &amp; métodos autorizados
          </h3>
          <ul className="mt-3 flex flex-wrap gap-2">
            {METODOS_PAGO.map((metodo) => (
              <li key={metodo}>
                <Badge variante="marino" className="px-3 py-2">
                  {metodo}
                </Badge>
              </li>
            ))}
          </ul>
        </div>
      </Container>

      <Container>
        <div className="flex flex-col gap-4 border-t border-marino py-6 text-sm md:flex-row md:items-center md:justify-between">
          <p className="text-pretty">
            © 2026 Belenes Joshua. Todos los derechos reservados. Arte sacro y decoración navideña
            artesanal.
          </p>
          <ul className="flex flex-wrap gap-x-6 gap-y-2">
            {LEGALES.map((enlace) => (
              <li key={enlace.href}>
                <Link
                  href={enlace.href}
                  className="transition-colors duration-150 hover:text-dorado-claro"
                >
                  {enlace.etiqueta}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </Container>
    </footer>
  );
}
