"use client";

import { useCallback, useEffect, useEffectEvent, useState } from "react";

interface Estado<T> {
  /** Clave y versión de la última respuesta recibida. */
  solicitud: string | null;
  clave: string | null;
  datos: T | null;
  error: unknown;
  recibidoEn: Date | null;
}

const INICIAL = { solicitud: null, clave: null, datos: null, error: null, recibidoEn: null };

/**
 * Carga datos de la API en el cliente y cancela la petición anterior si cambia la clave.
 * Con clave null no carga nada.
 */
export function useConsulta<T>(clave: string | null, cargar: (signal: AbortSignal) => Promise<T>) {
  const [estado, setEstado] = useState<Estado<T>>(INICIAL);
  const [version, setVersion] = useState(0);
  const solicitud = clave === null ? null : `${clave}#${version}`;
  const ejecutar = useEffectEvent(cargar);

  useEffect(() => {
    if (solicitud === null) return;
    const controlador = new AbortController();
    ejecutar(controlador.signal).then(
      (datos) => {
        if (controlador.signal.aborted) return;
        setEstado({ solicitud, clave, datos, error: null, recibidoEn: new Date() });
      },
      (error: unknown) => {
        if (controlador.signal.aborted) return;
        setEstado((anterior) => ({ ...anterior, solicitud, clave, error }));
      },
    );
    return () => controlador.abort();
  }, [solicitud, clave]);

  const cargando = solicitud !== null && estado.solicitud !== solicitud;
  const recargar = useCallback(() => setVersion((valor) => valor + 1), []);
  /** Sustituye los datos sin volver a pedirlos, p. ej. con la respuesta de un cambio. */
  const reemplazar = useCallback(
    (datos: T) => setEstado((anterior) => ({ ...anterior, datos, error: null, recibidoEn: new Date() })),
    [],
  );

  return {
    // Los datos de otra clave no se muestran (p. ej. el pedido anterior).
    datos: estado.clave === clave ? estado.datos : null,
    /** La última respuesta, aunque sea de otra clave (p. ej. para no vaciar contadores). */
    ultimos: estado.datos,
    error: cargando ? null : estado.error,
    cargando,
    recibidoEn: estado.recibidoEn,
    recargar,
    reemplazar,
  };
}
