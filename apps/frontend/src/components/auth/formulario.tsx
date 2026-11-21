"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState, type ComponentProps, type FormEvent, type ReactNode } from "react";
import type { FieldValues, Path, UseFormSetError } from "react-hook-form";

import { Button } from "@/components/ui/Button";
import { IconoAlerta, IconoCargando, IconoOjo, IconoOjoTachado } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { ErrorApi } from "@/lib/api";

import { useAuth } from "./AuthProvider";

/** Solo rutas internas: evita redirigir a otro sitio con ?siguiente=https://... */
export function destinoTrasAcceso(porDefecto = "/"): string {
  const siguiente = new URLSearchParams(window.location.search).get("siguiente") ?? "";
  const esInterna =
    siguiente.startsWith("/") && !siguiente.startsWith("//") && !siguiente.startsWith("/\\");
  if (!esInterna || siguiente.startsWith("/login") || siguiente.startsWith("/registro")) {
    return porDefecto;
  }
  return siguiente;
}

/**
 * Lleva al inicio a quien ya tiene sesión. Devuelve una función que hay que llamar
 * antes de enviar el formulario, para que esta redirección no pise la de "siguiente".
 */
export function useRedirigirSiHaySesion() {
  const { usuario, cargando } = useAuth();
  const router = useRouter();
  const enviando = useRef(false);

  useEffect(() => {
    if (!cargando && usuario && !enviando.current) router.replace("/");
  }, [cargando, usuario, router]);

  return () => {
    enviando.current = true;
  };
}

const MENSAJE_INESPERADO = "No se pudo completar la solicitud. Inténtalo de nuevo en unos minutos.";

/**
 * Coloca los errores de validación del backend en sus campos y devuelve el mensaje
 * general que queda (o null si todos tenían campo).
 */
export function aplicarErroresApi<T extends FieldValues>(
  error: unknown,
  setError: UseFormSetError<T>,
  camposDelFormulario: readonly Path<T>[],
): string | null {
  if (!(error instanceof ErrorApi)) return MENSAJE_INESPERADO;

  const sinCampo: string[] = [];
  let primero = true;
  for (const [campo, mensajes] of Object.entries(error.campos)) {
    const mensaje = mensajes.join(" ");
    if ((camposDelFormulario as readonly string[]).includes(campo)) {
      setError(campo as Path<T>, { type: "servidor", message: mensaje }, { shouldFocus: primero });
      primero = false;
    } else {
      sinCampo.push(mensaje);
    }
  }

  if (error.codigo === "datos_invalidos") return sinCampo.length ? sinCampo.join(" ") : null;
  return error.detalle;
}

/** Error general del formulario. La región existe siempre para que el anuncio funcione. */
export function AlertaFormulario({ mensaje }: { mensaje: string | null }) {
  return (
    <div role="alert">
      {mensaje && (
        <p className="flex gap-2 rounded-sm bg-peligro-suave p-3 text-sm text-pretty text-peligro">
          <IconoAlerta tamano={18} className="mt-px shrink-0" />
          {mensaje}
        </p>
      )}
    </div>
  );
}

interface PropsBotonEnviar {
  enviando: boolean;
  children: ReactNode;
  tamano?: ComponentProps<typeof Button>["tamano"];
  className?: string;
}

/** Botón de envío con indicador de carga. Ignora los clics mientras `enviando`. */
export function BotonEnviar({ enviando, children, tamano = "lg", className = "w-full" }: PropsBotonEnviar) {
  return (
    <Button type="submit" tamano={tamano} aria-disabled={enviando || undefined} className={className}>
      {children}
      {enviando && <IconoCargando tamano={18} />}
    </Button>
  );
}

/** Evita el doble envío sin usar `disabled`, que quitaría el foco del botón. */
export function alEnviarSinRepetir(enviando: boolean, enviar: (evento: FormEvent<HTMLFormElement>) => void) {
  return (evento: FormEvent<HTMLFormElement>) => {
    if (enviando) return evento.preventDefault();
    return enviar(evento);
  };
}

type PropsCampoPassword = Omit<ComponentProps<typeof Input>, "type" | "accesorio">;

export function CampoPassword(props: PropsCampoPassword) {
  const [visible, setVisible] = useState(false);
  return (
    <Input
      {...props}
      type={visible ? "text" : "password"}
      accesorio={
        <button
          type="button"
          aria-label="Mostrar contraseña"
          aria-pressed={visible}
          onClick={() => setVisible((valor) => !valor)}
          className="inline-flex size-10 items-center justify-center rounded-sm text-tinta-suave transition-colors duration-150 hover:text-marino-oscuro"
        >
          {visible ? <IconoOjoTachado tamano={18} /> : <IconoOjo tamano={18} />}
        </button>
      }
    />
  );
}
