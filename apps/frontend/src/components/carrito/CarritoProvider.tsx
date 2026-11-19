"use client";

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

import { useAuth } from "@/components/auth/AuthProvider";
import { carrito as apiCarrito } from "@/lib/api";
import type { ItemCarrito, ResumenCarrito } from "@/types/carrito";

interface ValorCarrito {
  /** null hasta la primera carga (o si falló). */
  resumen: ResumenCarrito | null;
  /** true durante la primera carga y al recargar tras iniciar o cerrar sesión. */
  cargando: boolean;
  /** Unidades en el carrito, para el contador del header. */
  totalUnidades: number;
  /** Cantidad de una variante que ya está en el carrito. */
  cantidadEnCarrito: (varianteId: number) => number;
  recargar: () => Promise<void>;
  agregar: (varianteId: number, cantidad: number) => Promise<ResumenCarrito>;
  actualizarCantidad: (itemId: number, cantidad: number) => Promise<ResumenCarrito>;
  eliminar: (itemId: number) => Promise<ResumenCarrito>;
  vaciar: () => Promise<ResumenCarrito>;
  /** Deja el carrito vacío sin llamar a la API, tras convertirlo en pedido. */
  vaciarLocal: () => void;
}

const ContextoCarrito = createContext<ValorCarrito | null>(null);

type Cambio = (resumen: ResumenCarrito) => ResumenCarrito;

// Los cambios optimistas solo tocan cantidades; los importes siempre llegan del backend.
function conItems(resumen: ResumenCarrito, items: ItemCarrito[]): ResumenCarrito {
  return { ...resumen, items, total_unidades: items.reduce((suma, i) => suma + i.cantidad, 0) };
}

export function CarritoProvider({ children }: { children: ReactNode }) {
  const { usuario, cargando: cargandoSesion } = useAuth();
  const [resumen, setResumen] = useState<ResumenCarrito | null>(null);
  const confirmado = useRef<ResumenCarrito | null>(null);
  // Solo la respuesta de la última petición actualiza el estado.
  const ultimaPeticion = useRef(0);

  // Al iniciar o cerrar sesión el backend fusiona o cambia de carrito: hay que recargarlo.
  const sesion = cargandoSesion ? null : (usuario?.id ?? "invitado");
  const [sesionCargada, setSesionCargada] = useState<number | string | null>(null);
  const cargando = sesion === null || sesionCargada !== sesion;

  const aplicar = useCallback((nuevo: ResumenCarrito) => {
    confirmado.current = nuevo;
    setResumen(nuevo);
  }, []);

  const recargar = useCallback(async () => {
    const peticion = ++ultimaPeticion.current;
    try {
      const nuevo = await apiCarrito.obtenerCarrito();
      if (peticion === ultimaPeticion.current) aplicar(nuevo);
    } catch {
      // Sin carrito el resto de la tienda sigue funcionando; el contador queda en 0.
    }
  }, [aplicar]);

  useEffect(() => {
    if (sesion === null) return;
    const peticion = ++ultimaPeticion.current;
    apiCarrito
      .obtenerCarrito()
      .then((nuevo) => {
        if (peticion === ultimaPeticion.current) aplicar(nuevo);
      })
      .catch(() => {})
      .finally(() => setSesionCargada(sesion));
  }, [sesion, aplicar]);

  const ejecutar = useCallback(
    async (peticion: () => Promise<ResumenCarrito>, optimista?: Cambio) => {
      const id = ++ultimaPeticion.current;
      if (optimista && confirmado.current) setResumen(optimista(confirmado.current));
      try {
        const nuevo = await peticion();
        if (id === ultimaPeticion.current) {
          aplicar(nuevo);
        } else {
          confirmado.current = nuevo;
        }
        return nuevo;
      } catch (error) {
        if (id === ultimaPeticion.current) setResumen(confirmado.current);
        throw error;
      }
    },
    [aplicar],
  );

  const agregar = useCallback(
    (varianteId: number, cantidad: number) =>
      ejecutar(
        () => apiCarrito.agregarItem(varianteId, cantidad),
        (actual) => ({ ...actual, total_unidades: actual.total_unidades + cantidad }),
      ),
    [ejecutar],
  );

  const actualizarCantidad = useCallback(
    (itemId: number, cantidad: number) =>
      ejecutar(
        () => apiCarrito.actualizarCantidad(itemId, cantidad),
        (actual) =>
          conItems(
            actual,
            actual.items.map((item) => (item.id === itemId ? { ...item, cantidad } : item)),
          ),
      ),
    [ejecutar],
  );

  const eliminar = useCallback(
    (itemId: number) =>
      ejecutar(
        () => apiCarrito.eliminarItem(itemId),
        (actual) => conItems(actual, actual.items.filter((item) => item.id !== itemId)),
      ),
    [ejecutar],
  );

  const vaciar = useCallback(
    () => ejecutar(() => apiCarrito.vaciarCarrito(), (actual) => conItems(actual, [])),
    [ejecutar],
  );

  const vaciarLocal = useCallback(() => {
    ++ultimaPeticion.current;
    aplicar({ items: [], total_unidades: 0, subtotal: "0.00", puede_continuar: true });
  }, [aplicar]);

  const cantidadEnCarrito = useCallback(
    (varianteId: number) =>
      resumen?.items.find((item) => item.variante_id === varianteId)?.cantidad ?? 0,
    [resumen],
  );

  const valor = useMemo<ValorCarrito>(
    () => ({
      resumen,
      cargando,
      totalUnidades: resumen?.total_unidades ?? 0,
      cantidadEnCarrito,
      recargar,
      agregar,
      actualizarCantidad,
      eliminar,
      vaciar,
      vaciarLocal,
    }),
    [
      resumen,
      cargando,
      cantidadEnCarrito,
      recargar,
      agregar,
      actualizarCantidad,
      eliminar,
      vaciar,
      vaciarLocal,
    ],
  );

  return <ContextoCarrito value={valor}>{children}</ContextoCarrito>;
}

export function useCarrito(): ValorCarrito {
  const valor = use(ContextoCarrito);
  if (!valor) throw new Error("useCarrito debe usarse dentro de <CarritoProvider>.");
  return valor;
}
