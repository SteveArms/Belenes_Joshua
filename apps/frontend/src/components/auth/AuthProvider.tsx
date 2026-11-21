"use client";

import { useRouter } from "next/navigation";
import { createContext, use, useCallback, useEffect, useMemo, useState, type ReactNode } from "react";

import { alExpirarSesion, usuarios } from "@/lib/api";
import type { DatosCuenta, DatosLogin, DatosRegistro, Usuario } from "@/types/usuario";

interface ValorAuth {
  /** null si no hay sesión (o mientras `cargando`). */
  usuario: Usuario | null;
  /** true hasta saber si hay sesión. */
  cargando: boolean;
  login: (datos: DatosLogin) => Promise<Usuario>;
  registro: (datos: DatosRegistro) => Promise<Usuario>;
  logout: () => Promise<void>;
  /** Actualiza los datos de la cuenta tras editar el perfil; el acceso al panel no cambia. */
  actualizarUsuario: (datos: DatosCuenta) => void;
}

const ContextoAuth = createContext<ValorAuth | null>(null);

/**
 * Guarda solo los datos públicos del usuario. Los tokens viven en cookies httpOnly
 * que pone el backend; ni este contexto ni el navegador pueden leerlos.
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    alExpirarSesion((rutaLogin) => {
      setUsuario(null);
      router.push(rutaLogin);
    });
    return () => alExpirarSesion(null);
  }, [router]);

  useEffect(() => {
    const controlador = new AbortController();

    async function cargarSesion() {
      try {
        await usuarios.obtenerCsrf();
        const actual = await usuarios.obtenerUsuarioActual({ signal: controlador.signal });
        if (!controlador.signal.aborted) setUsuario(actual);
      } catch {
        if (!controlador.signal.aborted) setUsuario(null);
      } finally {
        if (!controlador.signal.aborted) setCargando(false);
      }
    }

    cargarSesion();
    return () => controlador.abort();
  }, []);

  const login = useCallback(async (datos: DatosLogin) => {
    const nuevo = await usuarios.login(datos);
    setUsuario(nuevo);
    return nuevo;
  }, []);

  const registro = useCallback(async (datos: DatosRegistro) => {
    const nuevo = await usuarios.registro(datos);
    setUsuario(nuevo);
    return nuevo;
  }, []);

  const logout = useCallback(async () => {
    try {
      await usuarios.logout();
    } finally {
      setUsuario(null);
    }
  }, []);

  const actualizarUsuario = useCallback((datos: DatosCuenta) => {
    setUsuario((actual) => (actual ? { ...actual, ...datos } : actual));
  }, []);

  const valor = useMemo(
    () => ({ usuario, cargando, login, registro, logout, actualizarUsuario }),
    [usuario, cargando, login, registro, logout, actualizarUsuario],
  );

  return <ContextoAuth value={valor}>{children}</ContextoAuth>;
}

export function useAuth(): ValorAuth {
  const valor = use(ContextoAuth);
  if (!valor) throw new Error("useAuth debe usarse dentro de <AuthProvider>.");
  return valor;
}
