import Link from "next/link";

import { Badge } from "@/components/ui/Badge";
import { Container } from "@/components/ui/Container";
import { IconoSello } from "@/components/ui/Iconos";

const COLUMNAS = [
  {
    titulo: "Colecciones",
    columnas: "lg:col-span-3",
    enlaces: [
      { href: "/", etiqueta: "Inicio" },
      { href: "/catalogo", etiqueta: "Catálogo completo" },
      { href: "/carrito", etiqueta: "Mi carrito" },
      { href: "/catalogo", etiqueta: "Comprar ahora" },
      { href: "/perfil", etiqueta: "Mi cuenta" },
    ],
  },
  {
    titulo: "Atención al cliente",
    columnas: "lg:col-span-3",
    enlaces: [
      { href: "/nosotros", etiqueta: "Sobre el taller" },
      { href: "/contacto", etiqueta: "Contacto directo" },
      { href: "/login", etiqueta: "Acceso clientes" },
      { href: "/perfil#pedidos", etiqueta: "Seguimiento de órdenes" },
      { href: "/soporte", etiqueta: "Soporte" },
    ],
  },
];

const METODOS_PAGO = ["Yape", "Plin", "BCP", "BBVA", "Visa"];

const LEGALES = [
  { href: "/privacidad", etiqueta: "Privacidad" },
  { href: "/terminos", etiqueta: "Términos & condiciones" },
];

const claseTituloColumna = "font-serif text-lg leading-snug font-bold text-dorado-suave uppercase";
const claseEnlace = "text-sm text-crema transition-colors duration-150 hover:text-dorado-claro";

export function Footer() {
  return (
    <footer className="bg-marino-oscuro text-bruma">
      <Container className="grid gap-10 py-12 sm:grid-cols-2 lg:grid-cols-12 lg:gap-8">
        <div className="sm:col-span-2 lg:col-span-6">
          <Link href="/" className="inline-block font-serif text-2xl font-bold text-crema">
            Belenes Joshua
          </Link>
          <p className="mt-4 max-w-md text-base leading-relaxed text-pretty">
            Casitas y decoraciones hechas a mano para que armes el nacimiento de tus sueños
            y des vida a tu propia villa navideña, Navidad tras Navidad.    
          </p>
          <p className="mt-6 flex items-center gap-2 text-xs font-bold tracking-wider text-dorado-suave uppercase">
            <IconoSello tamano={18} className="shrink-0" />
            Productos artesanales hechos a mano
          </p>
        </div>

        {COLUMNAS.map((columna) => (
          <nav key={columna.titulo} aria-label={columna.titulo} className={columna.columnas}>
            <h2 className={claseTituloColumna}>{columna.titulo}</h2>
            <ul className="mt-4 flex flex-col gap-2.5">
              {columna.enlaces.map((enlace) => (
                <li key={enlace.etiqueta}>
                  <Link href={enlace.href} className={claseEnlace}>
                    {enlace.etiqueta}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        ))}
      </Container>

      <Container>
        <div className="flex flex-col gap-6 border-t border-marino py-6 text-sm lg:flex-row lg:items-center lg:justify-between">
          <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-center sm:gap-x-6">
            <p>© 2026 Belenes Joshua. Todos los derechos reservados.</p>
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

          <div className="flex flex-wrap items-center gap-3">
            <h2 className="text-xs font-semibold tracking-wider uppercase">Pagos seguros</h2>
            <ul className="flex flex-wrap gap-1.5">
              {METODOS_PAGO.map((metodo) => (
                <li key={metodo}>
                  <Badge variante="marino" className="px-2.5 py-1.5">
                    {metodo}
                  </Badge>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </Container>
    </footer>
  );
}
