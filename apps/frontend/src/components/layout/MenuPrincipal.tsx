"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef, useState, type KeyboardEvent } from "react";

import { IconoBuscar, IconoCerrar, IconoCorazon, IconoMenu } from "@/components/ui/Iconos";

import { ENLACES_PRINCIPALES, esRutaActiva } from "./enlaces";

/** Navegación de escritorio (lg en adelante). */
export function NavegacionEscritorio() {
  return <EnlacesEscritorio ruta={usePathname()} />;
}

export function EnlacesEscritorio({ ruta }: { ruta: string }) {
  return (
    <nav aria-label="Principal" className="hidden lg:block">
      <ul className="flex items-center gap-8">
        {ENLACES_PRINCIPALES.map(({ href, etiqueta }) => {
          const activo = esRutaActiva(ruta, href);
          return (
            <li key={href}>
              <Link
                href={href}
                aria-current={activo ? "page" : undefined}
                className={`inline-flex min-h-10 items-center text-sm font-medium tracking-widest uppercase transition-colors duration-150 ${
                  activo ? "text-dorado-oscuro" : "text-tinta hover:text-dorado-oscuro"
                }`}
              >
                {etiqueta}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

/** Botón hamburguesa y panel desplegable (por debajo de lg). */
export function MenuMovil() {
  const ruta = usePathname();
  const [abierto, setAbierto] = useState(false);
  const boton = useRef<HTMLButtonElement>(null);

  function cerrar(devolverFoco = false) {
    setAbierto(false);
    if (devolverFoco) boton.current?.focus();
  }

  function alPulsarTecla(evento: KeyboardEvent) {
    if (evento.key === "Escape" && abierto) cerrar(true);
  }

  const claseEnlace = "flex min-h-12 items-center text-sm font-medium tracking-widest uppercase";

  return (
    <div className="lg:hidden" onKeyDown={alPulsarTecla}>
      <button
        ref={boton}
        type="button"
        aria-expanded={abierto}
        aria-controls="menu-movil"
        aria-label={abierto ? "Cerrar menú" : "Abrir menú"}
        onClick={() => setAbierto((valor) => !valor)}
        className="inline-flex size-10 items-center justify-center rounded-full text-marino-oscuro transition-colors duration-150 hover:bg-crema"
      >
        {abierto ? <IconoCerrar tamano={24} /> : <IconoMenu tamano={24} />}
      </button>

      <nav
        id="menu-movil"
        aria-label="Principal"
        hidden={!abierto}
        className="absolute inset-x-0 top-full z-40 border-t border-linea bg-blanco shadow-tarjeta"
      >
        <ul className="flex flex-col px-4 py-2 sm:px-6">
          {ENLACES_PRINCIPALES.map(({ href, etiqueta }) => {
            const activo = esRutaActiva(ruta, href);
            return (
              <li key={href}>
                <Link
                  href={href}
                  aria-current={activo ? "page" : undefined}
                  onClick={() => cerrar()}
                  className={`${claseEnlace} ${activo ? "text-dorado-oscuro" : "text-tinta"}`}
                >
                  {etiqueta}
                </Link>
              </li>
            );
          })}
        </ul>
        {/* En móvil, Buscar y Favoritos no caben en la barra: se muestran aquí */}
        <ul className="flex flex-col border-t border-linea px-4 py-2 sm:px-6 md:hidden">
          <li>
            <Link href="/catalogo" onClick={() => cerrar()} className={`${claseEnlace} gap-3 text-tinta`}>
              <IconoBuscar />
              Buscar
            </Link>
          </li>
          <li>
            <Link href="/favoritos" onClick={() => cerrar()} className={`${claseEnlace} gap-3 text-tinta`}>
              <IconoCorazon />
              Favoritos
            </Link>
          </li>
        </ul>
      </nav>
    </div>
  );
}
