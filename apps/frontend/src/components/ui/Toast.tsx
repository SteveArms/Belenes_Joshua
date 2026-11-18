"use client";

import Link from "next/link";
import {
  createContext,
  use,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { IconoAlerta, IconoCerrar, IconoCheckCirculo } from "./Iconos";

type TipoAviso = "exito" | "error";

interface AccionAviso {
  etiqueta: string;
  href: string;
}

interface OpcionesAviso {
  /** Enlace junto al mensaje, p. ej. "Ver carrito". */
  accion?: AccionAviso;
}

interface Aviso extends OpcionesAviso {
  id: number;
  tipo: TipoAviso;
  mensaje: string;
}

interface ValorToast {
  exito: (mensaje: string, opciones?: OpcionesAviso) => void;
  error: (mensaje: string, opciones?: OpcionesAviso) => void;
}

const ContextoToast = createContext<ValorToast | null>(null);

const DURACION_EXITO_MS = 5000;

/**
 * Avisos flotantes. Los de éxito se cierran solos; los de error se quedan hasta que
 * la persona los cierra. La región role="status" existe desde el inicio para que los
 * lectores de pantalla anuncien cada aviso, y el foco nunca se mueve.
 */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [avisos, setAvisos] = useState<Aviso[]>([]);
  const siguienteId = useRef(0);

  const cerrar = useCallback((id: number) => {
    setAvisos((actuales) => actuales.filter((aviso) => aviso.id !== id));
  }, []);

  const mostrar = useCallback((tipo: TipoAviso, mensaje: string, opciones?: OpcionesAviso) => {
    const id = ++siguienteId.current;
    setAvisos((actuales) => [...actuales.slice(-2), { id, tipo, mensaje, ...opciones }]);
  }, []);

  const valor = useMemo<ValorToast>(
    () => ({
      exito: (m, o) => mostrar("exito", m, o),
      error: (m, o) => mostrar("error", m, o),
    }),
    [mostrar],
  );

  return (
    <ContextoToast value={valor}>
      {children}
      <div
        role="status"
        className="pointer-events-none fixed inset-x-4 bottom-4 z-50 flex flex-col items-end gap-2 sm:start-auto sm:end-6 sm:bottom-6"
      >
        {avisos.map((aviso) => (
          <ElementoAviso key={aviso.id} aviso={aviso} alCerrar={cerrar} />
        ))}
      </div>
    </ContextoToast>
  );
}

function ElementoAviso({ aviso, alCerrar }: { aviso: Aviso; alCerrar: (id: number) => void }) {
  // Con el cursor o el foco encima no se cierra, para dar tiempo a usar el enlace.
  const [pausado, setPausado] = useState(false);

  useEffect(() => {
    if (aviso.tipo !== "exito" || pausado) return;
    const temporizador = setTimeout(() => alCerrar(aviso.id), DURACION_EXITO_MS);
    return () => clearTimeout(temporizador);
  }, [aviso, alCerrar, pausado]);

  const esError = aviso.tipo === "error";
  return (
    <div
      onPointerEnter={() => setPausado(true)}
      onPointerLeave={() => setPausado(false)}
      onFocus={() => setPausado(true)}
      onBlur={(evento) => {
        if (!evento.currentTarget.contains(evento.relatedTarget)) setPausado(false);
      }}
      className="pointer-events-auto flex w-full max-w-sm items-start gap-3 rounded-lg border border-transparent bg-blanco p-4 shadow-tarjeta"
    >
      {esError ? (
        <IconoAlerta tamano={20} className="mt-0.5 shrink-0 text-peligro" />
      ) : (
        <IconoCheckCirculo tamano={20} className="mt-0.5 shrink-0 text-olivo-oscuro" />
      )}
      <div className="flex flex-1 flex-wrap items-baseline gap-x-3 gap-y-1">
        <p className="text-sm text-pretty text-tinta">{aviso.mensaje}</p>
        {aviso.accion ? (
          <Link
            href={aviso.accion.href}
            onClick={() => alCerrar(aviso.id)}
            className="text-sm font-semibold text-marino-oscuro underline underline-offset-4 hover:text-marino"
          >
            {aviso.accion.etiqueta}
          </Link>
        ) : null}
      </div>
      <button
        type="button"
        aria-label="Cerrar aviso"
        onClick={() => alCerrar(aviso.id)}
        className="-me-2 -mt-2 inline-flex size-9 shrink-0 items-center justify-center rounded-full text-tinta transition-colors duration-150 hover:bg-crema"
      >
        <IconoCerrar tamano={16} />
      </button>
    </div>
  );
}

export function useToast(): ValorToast {
  const valor = use(ContextoToast);
  if (!valor) throw new Error("useToast debe usarse dentro de <ToastProvider>.");
  return valor;
}
