"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import {
  IconoCandado,
  IconoCargando,
  IconoCasa,
  IconoFlecha,
  IconoHoja,
  IconoPaquete,
  IconoUsuario,
} from "@/components/ui/Iconos";
import { useToast } from "@/components/ui/Toast";

import { CabeceraPerfil } from "./CabeceraPerfil";
import { SeccionDatos } from "./SeccionDatos";
import { SeccionDirecciones } from "./SeccionDirecciones";
import { SeccionPedidos } from "./SeccionPedidos";
import { SeccionSeguridad } from "./SeccionSeguridad";

const SECCIONES = [
  { href: "#pedidos", etiqueta: "Mis pedidos", Icono: IconoPaquete },
  { href: "#direcciones", etiqueta: "Mis direcciones", Icono: IconoCasa },
  { href: "#datos", etiqueta: "Datos personales", Icono: IconoUsuario },
  { href: "#seguridad", etiqueta: "Contraseña", Icono: IconoCandado },
];

export function PanelPerfil() {
  const { usuario, cargando, logout } = useAuth();
  const router = useRouter();
  const toast = useToast();
  const [cerrandoSesion, setCerrandoSesion] = useState(false);
  const tuvoSesion = useRef(false);

  useEffect(() => {
    if (usuario) tuvoSesion.current = true;
    // El proxy dejó pasar por la cookie, pero la sesión ya no era válida. Si la sesión
    // se cerró desde esta página, quien la cerró ya decide a dónde navegar.
    if (!cargando && !usuario && !tuvoSesion.current) {
      router.replace("/login?siguiente=%2Fperfil");
    }
  }, [cargando, usuario, router]);

  async function cerrarSesion() {
    setCerrandoSesion(true);
    try {
      await logout();
      router.replace("/");
    } catch {
      toast.error("No se pudo cerrar la sesión. Inténtalo de nuevo.");
      setCerrandoSesion(false);
    }
  }

  if (!usuario) {
    return (
      <Container className="py-16">
        <p role="status" className="flex items-center justify-center gap-3 text-tinta">
          <IconoCargando tamano={20} />
          Cargando tu perfil…
        </p>
      </Container>
    );
  }

  return (
    <Container className="py-10">
      <CabeceraPerfil usuario={usuario} cerrandoSesion={cerrandoSesion} alCerrarSesion={cerrarSesion} />

      <div className="mt-8 grid gap-8 lg:grid-cols-[16rem_minmax(0,1fr)] lg:items-start">
        <aside className="flex flex-col gap-6 lg:sticky lg:top-6">
          <nav aria-label="Secciones del perfil">
            <Card relleno={false} className="p-2">
              <ul className="grid grid-cols-2 gap-1 lg:grid-cols-1">
                {SECCIONES.map(({ href, etiqueta, Icono }) => (
                  <li key={href}>
                    <a
                      href={href}
                      className="flex min-h-10 items-center gap-3 rounded-md px-3 text-sm font-medium text-tinta transition-colors duration-150 hover:bg-crema hover:text-marino-oscuro"
                    >
                      <Icono tamano={18} className="shrink-0 text-dorado-oscuro" />
                      {etiqueta}
                    </a>
                  </li>
                ))}
              </ul>
            </Card>
          </nav>

          <div className="hidden rounded-lg bg-olivo-oscuro p-5 text-crema lg:block">
            <p className="flex items-center gap-2 text-xs font-semibold tracking-wider text-dorado-suave uppercase">
              <IconoHoja tamano={14} />
              Cuidado artesanal
            </p>
            <p className="mt-3 font-serif text-xl leading-snug font-bold text-balance">
              Conservación de óleos y maderas nobles
            </p>
            <p className="mt-2 text-sm text-pretty">
              Mantén tus piezas alejadas de la luz solar directa y la humedad. Límpialas con un paño
              suave y cera virgen de abejas.
            </p>
            <Link
              href="/guia-de-cuidado"
              className="mt-4 inline-flex min-h-10 items-center gap-2 text-xs font-semibold tracking-wider text-dorado-suave uppercase underline-offset-4 hover:underline"
            >
              Leer la guía de cuidado
              <IconoFlecha tamano={14} />
            </Link>
          </div>
        </aside>

        <div className="flex flex-col gap-12">
          <SeccionPedidos />
          <SeccionDirecciones />
          <SeccionDatos usuario={usuario} />
          <SeccionSeguridad />
        </div>
      </div>
    </Container>
  );
}
