"use client";

import Link from "next/link";
import { useRef, useState, type KeyboardEvent } from "react";

import { IconoCerrar, IconoMenu } from "@/components/ui/Iconos";

import { MenuSecciones } from "./MenuSecciones";

function Logo() {
  return (
    <Link
      href="/panel"
      className="font-serif text-3xl leading-none font-bold whitespace-nowrap text-blanco focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-blanco"
    >
      Belenes Joshua
    </Link>
  );
}

function PieLateral() {
  return (
    <p className="text-xs font-semibold tracking-[0.15em] text-blanco/70 uppercase">
      Tienda peruana · S/
    </p>
  );
}

/** Barra lateral fija desde lg; por debajo, una barra con el menú desplegable. */
export function BarraLateral() {
  return (
    <>
      <aside className="sticky top-0 hidden h-dvh w-80 shrink-0 flex-col bg-marino px-5 pt-9 pb-10 lg:flex">
        <div className="px-4">
          <Logo />
        </div>
        <nav aria-label="Panel" className="mt-16 flex-1 overflow-y-auto overscroll-contain">
          <MenuSecciones />
        </nav>
        <div className="px-4">
          <PieLateral />
        </div>
      </aside>
      <MenuMovilPanel />
    </>
  );
}

function MenuMovilPanel() {
  const [abierto, setAbierto] = useState(false);
  const boton = useRef<HTMLButtonElement>(null);

  function alPulsarTecla(evento: KeyboardEvent) {
    if (evento.key === "Escape" && abierto) {
      setAbierto(false);
      boton.current?.focus();
    }
  }

  return (
    <div className="relative z-40 bg-marino lg:hidden" onKeyDown={alPulsarTecla}>
      <div className="flex min-h-16 items-center justify-between gap-4 px-4 sm:px-6">
        <Logo />
        <button
          ref={boton}
          type="button"
          aria-expanded={abierto}
          aria-controls="menu-panel"
          onClick={() => setAbierto((valor) => !valor)}
          className="inline-flex min-h-10 items-center gap-2 rounded-sm px-3 text-sm font-semibold tracking-wide text-blanco uppercase transition-colors duration-150 hover:bg-blanco/10 focus-visible:outline-2 focus-visible:outline-blanco"
        >
          {abierto ? <IconoCerrar tamano={22} /> : <IconoMenu tamano={22} />}
          Menú
        </button>
      </div>
      <nav
        id="menu-panel"
        aria-label="Panel"
        hidden={!abierto}
        className="absolute inset-x-0 top-full max-h-[calc(100dvh-4rem)] overflow-y-auto overscroll-contain bg-marino px-4 pt-2 pb-6 shadow-flotante sm:px-6"
      >
        <MenuSecciones alNavegar={() => setAbierto(false)} />
        <div className="mt-6 px-5">
          <PieLateral />
        </div>
      </nav>
    </div>
  );
}
