"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Fragment, useRef, useState, type KeyboardEvent } from "react";

import { IconoCerrar, IconoChevronDerecha, IconoMenu, IconoTienda } from "@/components/ui/Iconos";

import { MarcaPanel } from "./MarcaPanel";
import { MenuSecciones } from "./MenuSecciones";
import { migasDePan } from "./navegacion";
import { TarjetaUsuario } from "./TarjetaUsuario";

function EnlaceTienda({ className = "" }: { className?: string }) {
  return (
    <Link
      href="/"
      className={`inline-flex min-h-10 items-center gap-2 rounded-md px-3 text-sm font-semibold tracking-wide transition-colors duration-150 ${className}`}
    >
      <IconoTienda tamano={18} />
      Ver tienda
    </Link>
  );
}

function MigasDePan() {
  const migas = migasDePan(usePathname());
  return (
    <nav aria-label="Ruta" className="min-w-0">
      <ol className="flex min-w-0 items-center gap-2 text-sm">
        <li className="text-tinta">Panel</li>
        {migas.map((miga) => (
          <Fragment key={miga.etiqueta}>
            <li aria-hidden className="text-tinta">
              <IconoChevronDerecha tamano={14} className="rtl:-scale-x-100" />
            </li>
            <li className="min-w-0 truncate">
              {miga.href ? (
                <Link href={miga.href} className="text-tinta underline-offset-4 hover:text-marino-oscuro hover:underline">
                  {miga.etiqueta}
                </Link>
              ) : (
                <span aria-current="page" className="font-semibold text-marino-oscuro">
                  {miga.etiqueta}
                </span>
              )}
            </li>
          </Fragment>
        ))}
      </ol>
    </nav>
  );
}

function MenuMovil() {
  const [abierto, setAbierto] = useState(false);
  const boton = useRef<HTMLButtonElement>(null);

  function alPulsarTecla(evento: KeyboardEvent) {
    if (evento.key === "Escape" && abierto) {
      setAbierto(false);
      boton.current?.focus();
    }
  }

  return (
    <div className="relative bg-marino-oscuro lg:hidden" onKeyDown={alPulsarTecla}>
      <div className="flex min-h-16 items-center justify-between gap-4 px-4 sm:px-6">
        <MarcaPanel />
        <button
          ref={boton}
          type="button"
          aria-expanded={abierto}
          aria-controls="menu-panel"
          aria-label={abierto ? "Cerrar menú" : "Abrir menú"}
          onClick={() => setAbierto((valor) => !valor)}
          className="inline-flex size-11 shrink-0 items-center justify-center rounded-md text-crema transition-colors duration-150 hover:bg-blanco/10 focus-visible:outline-2 focus-visible:outline-blanco"
        >
          {abierto ? <IconoCerrar tamano={22} /> : <IconoMenu tamano={22} />}
        </button>
      </div>
      <div
        id="menu-panel"
        hidden={!abierto}
        className="absolute inset-x-0 top-full max-h-[calc(100dvh-4rem)] overflow-y-auto overscroll-contain bg-marino-oscuro px-4 pt-2 pb-5 shadow-flotante sm:px-6"
      >
        <nav aria-label="Panel">
          <MenuSecciones alNavegar={() => setAbierto(false)} />
        </nav>
        <div className="mt-4 flex flex-col gap-3 border-t border-blanco/10 pt-4">
          <EnlaceTienda className="self-start text-dorado-suave hover:bg-blanco/10" />
          <TarjetaUsuario />
        </div>
      </div>
    </div>
  );
}

/** Barra superior fija: en móvil, logo y menú; desde lg, la ruta actual y el enlace a la tienda. */
export function BarraSuperior() {
  return (
    <header className="sticky top-0 z-30">
      <MenuMovil />
      <div className="hidden border-b border-linea/60 bg-blanco/85 backdrop-blur-md lg:block">
        <div className="flex min-h-16 items-center justify-between gap-6 px-9">
          <MigasDePan />
          <EnlaceTienda className="shrink-0 text-dorado-oscuro hover:bg-crema hover:text-marino-oscuro" />
        </div>
      </div>
    </header>
  );
}
