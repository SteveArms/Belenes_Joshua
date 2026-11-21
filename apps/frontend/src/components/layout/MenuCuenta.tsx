"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState, type KeyboardEvent } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { IconoArchivo, IconoChevronAbajo, IconoSalir, IconoUsuario } from "@/components/ui/Iconos";

const RUTAS_PRIVADAS = ["/perfil", "/checkout"];

const claseDisparador =
  "inline-flex min-h-10 items-center gap-3 rounded-lg text-sm font-semibold tracking-wide text-marino-oscuro uppercase";

const claseElemento =
  "flex min-h-10 w-full items-center gap-3 px-4 text-start text-sm font-medium text-tinta transition-colors duration-150 hover:bg-crema focus:bg-crema";

function Avatar() {
  return (
    <span className="inline-flex size-8 shrink-0 items-center justify-center rounded-lg bg-marino-oscuro text-blanco">
      <IconoUsuario tamano={18} />
    </span>
  );
}

/** "Iniciar sesión" o el nombre del usuario con su menú (patrón APG de menu button). */
export function MenuCuenta() {
  const { usuario, cargando, logout } = useAuth();

  if (cargando) {
    // Reserva el sitio del enlace para que la barra no salte al terminar de cargar.
    return (
      <span aria-hidden className={`${claseDisparador} opacity-60`}>
        <Avatar />
        <span className="invisible max-sm:hidden">Iniciar sesión</span>
      </span>
    );
  }

  if (!usuario) {
    return (
      <Link href="/login" className={claseDisparador}>
        <Avatar />
        <span className="sr-only sm:not-sr-only">Iniciar sesión</span>
      </Link>
    );
  }

  return (
    <MenuUsuario
      nombre={usuario.first_name || usuario.email}
      esPersonal={usuario.es_personal}
      alCerrarSesion={logout}
    />
  );
}

interface PropsMenuUsuario {
  nombre: string;
  esPersonal: boolean;
  alCerrarSesion: () => Promise<void>;
}

function MenuUsuario({ nombre, esPersonal, alCerrarSesion }: PropsMenuUsuario) {
  const router = useRouter();
  const ruta = usePathname();
  const id = useId();
  const [abierto, setAbierto] = useState(false);
  const focoAlAbrir = useRef<"primero" | "ultimo">("primero");
  const contenedor = useRef<HTMLDivElement>(null);
  const boton = useRef<HTMLButtonElement>(null);
  const menu = useRef<HTMLUListElement>(null);

  const elementos = () =>
    Array.from(menu.current?.querySelectorAll<HTMLElement>('[role="menuitem"]') ?? []);

  useEffect(() => {
    if (!abierto) return;
    const lista = elementos();
    (focoAlAbrir.current === "primero" ? lista[0] : lista.at(-1))?.focus();
  }, [abierto]);

  useEffect(() => {
    if (!abierto) return;
    function alPulsarFuera(evento: PointerEvent) {
      if (!contenedor.current?.contains(evento.target as Node)) setAbierto(false);
    }
    document.addEventListener("pointerdown", alPulsarFuera);
    return () => document.removeEventListener("pointerdown", alPulsarFuera);
  }, [abierto]);

  function abrir(foco: "primero" | "ultimo") {
    focoAlAbrir.current = foco;
    setAbierto(true);
  }

  function cerrar(devolverFoco: boolean) {
    setAbierto(false);
    if (devolverFoco) boton.current?.focus();
  }

  function alPulsarTeclaBoton(evento: KeyboardEvent<HTMLButtonElement>) {
    if (evento.key === "ArrowDown" || evento.key === "ArrowUp") {
      evento.preventDefault();
      abrir(evento.key === "ArrowDown" ? "primero" : "ultimo");
    }
  }

  function alPulsarTeclaMenu(evento: KeyboardEvent<HTMLUListElement>) {
    const lista = elementos();
    const actual = lista.indexOf(document.activeElement as HTMLElement);
    const mover = (indice: number) => {
      evento.preventDefault();
      lista[(indice + lista.length) % lista.length]?.focus();
    };

    switch (evento.key) {
      case "ArrowDown":
        return mover(actual + 1);
      case "ArrowUp":
        return mover(actual - 1);
      case "Home":
        return mover(0);
      case "End":
        return mover(lista.length - 1);
      case "Escape":
        evento.preventDefault();
        return cerrar(true);
      case "Tab":
        return cerrar(false);
    }
  }

  async function cerrarSesion() {
    cerrar(false);
    await alCerrarSesion();
    if (RUTAS_PRIVADAS.some((privada) => ruta === privada || ruta.startsWith(`${privada}/`))) {
      router.replace("/");
    }
  }

  return (
    <div ref={contenedor} className="relative">
      <button
        ref={boton}
        id={`${id}-boton`}
        type="button"
        aria-haspopup="menu"
        aria-expanded={abierto}
        aria-controls={`${id}-menu`}
        onClick={() => (abierto ? cerrar(false) : abrir("primero"))}
        onKeyDown={alPulsarTeclaBoton}
        className={claseDisparador}
      >
        <Avatar />
        <span className="max-w-32 truncate max-sm:sr-only">{nombre}</span>
        <span className="sr-only">, menú de cuenta</span>
        <IconoChevronAbajo
          tamano={16}
          className={`shrink-0 max-sm:hidden ${abierto ? "rotate-180" : ""}`}
        />
      </button>

      <ul
        ref={menu}
        id={`${id}-menu`}
        role="menu"
        aria-labelledby={`${id}-boton`}
        hidden={!abierto}
        onKeyDown={alPulsarTeclaMenu}
        className="absolute end-0 top-full z-50 mt-2 w-max min-w-48 overflow-hidden rounded-lg border border-transparent bg-blanco py-1 shadow-flotante"
      >
        {esPersonal && (
          <li role="none">
            <Link
              href="/panel"
              role="menuitem"
              tabIndex={-1}
              onClick={() => cerrar(false)}
              className={claseElemento}
            >
              <IconoArchivo tamano={18} />
              Panel de administración
            </Link>
          </li>
        )}
        <li role="none">
          <Link
            href="/perfil"
            role="menuitem"
            tabIndex={-1}
            onClick={() => cerrar(false)}
            className={claseElemento}
          >
            <IconoUsuario tamano={18} />
            Mi perfil
          </Link>
        </li>
        <li role="none">
          <button
            type="button"
            role="menuitem"
            tabIndex={-1}
            onClick={cerrarSesion}
            className={claseElemento}
          >
            <IconoSalir tamano={18} />
            Cerrar sesión
          </button>
        </li>
      </ul>
    </div>
  );
}
