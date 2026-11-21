"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

/**
 * Avisa antes de perder cambios sin guardar: al recargar o cerrar la pestaña (aviso del
 * navegador) y al seguir un enlace interno (devuelve el destino pendiente para un modal).
 * El botón "atrás" del navegador no se puede interceptar en el App Router.
 */
export function useAvisoSalida(hayCambios: boolean) {
  const router = useRouter();
  const [destino, setDestino] = useState<string | null>(null);

  useEffect(() => {
    if (!hayCambios) return;

    function alSalir(evento: BeforeUnloadEvent) {
      evento.preventDefault();
    }

    function alHacerClic(evento: MouseEvent) {
      if (evento.defaultPrevented || evento.button !== 0) return;
      if (evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return;
      const enlace = (evento.target as Element | null)?.closest("a[href]");
      if (!(enlace instanceof HTMLAnchorElement) || enlace.target === "_blank") return;
      const url = new URL(enlace.href);
      if (url.origin !== window.location.origin) return;
      evento.preventDefault();
      setDestino(`${url.pathname}${url.search}${url.hash}`);
    }

    window.addEventListener("beforeunload", alSalir);
    document.addEventListener("click", alHacerClic, true);
    return () => {
      window.removeEventListener("beforeunload", alSalir);
      document.removeEventListener("click", alHacerClic, true);
    };
  }, [hayCambios]);

  /** Navega a `href`, preguntando antes si hay cambios. */
  const salir = useCallback(
    (href: string) => {
      if (hayCambios) setDestino(href);
      else router.push(href);
    },
    [hayCambios, router],
  );

  return {
    destino,
    salir,
    cancelar: () => setDestino(null),
    confirmar: () => {
      const href = destino;
      setDestino(null);
      if (href) router.push(href);
    },
  };
}
