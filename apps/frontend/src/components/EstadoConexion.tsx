"use client";

import { useEffect, useState } from "react";

import { Boton } from "@/components/ui/Boton";
import { ErrorApi, obtenerSalud } from "@/lib/api";

type Estado =
  | { tipo: "cargando" }
  | { tipo: "ok" }
  | { tipo: "error"; titulo: string; descripcion: string };

const URL_API = process.env.NEXT_PUBLIC_API_URL ?? "(sin configurar)";

function describirError(error: unknown): Extract<Estado, { tipo: "error" }> {
  if (!(error instanceof ErrorApi)) {
    return {
      tipo: "error",
      titulo: "Error inesperado",
      descripcion: "No se pudo completar la comprobación. Revisa la consola del navegador.",
    };
  }
  switch (error.codigo) {
    case "sin_conexion":
      return {
        tipo: "error",
        titulo: "Sin conexión con el backend",
        descripcion: `No se pudo contactar con ${URL_API}. Comprueba que Django está en marcha (python manage.py runserver).`,
      };
    case "base_de_datos_no_disponible":
      return {
        tipo: "error",
        titulo: "La base de datos no responde",
        descripcion: `${error.detalle} Comprueba que PostgreSQL está en marcha (docker compose up -d).`,
      };
    case "configuracion_invalida":
      return {
        tipo: "error",
        titulo: "Falta configuración",
        descripcion: `${error.detalle} Copia .env.example como .env.local y reinicia el servidor de Next.js.`,
      };
    default:
      return { tipo: "error", titulo: "El backend devolvió un error", descripcion: error.detalle };
  }
}

async function verificar(signal?: AbortSignal): Promise<Estado> {
  try {
    await obtenerSalud({ signal });
    return { tipo: "ok" };
  } catch (error) {
    return describirError(error);
  }
}

/** Consulta GET /api/health/ desde el navegador (así también se comprueba CORS). */
export function EstadoConexion() {
  const [estado, setEstado] = useState<Estado>({ tipo: "cargando" });

  useEffect(() => {
    const controlador = new AbortController();
    verificar(controlador.signal).then((nuevo) => {
      if (!controlador.signal.aborted) setEstado(nuevo);
    });
    return () => controlador.abort();
  }, []);

  function comprobarDeNuevo() {
    setEstado({ tipo: "cargando" });
    verificar().then(setEstado);
  }

  const cargando = estado.tipo === "cargando";

  return (
    <div className="flex flex-col items-start gap-4">
      <div
        role="status"
        className={`flex w-full gap-3 rounded-xl border p-4 ${
          estado.tipo === "ok"
            ? "border-transparent bg-exito-fondo"
            : estado.tipo === "error"
              ? "border-transparent bg-peligro-fondo"
              : "border-borde bg-superficie"
        }`}
      >
        <IconoEstado tipo={estado.tipo} />
        <div className="min-w-0">
          {estado.tipo === "cargando" && <p className="font-medium">Comprobando la conexión…</p>}
          {estado.tipo === "ok" && (
            <>
              <p className="font-medium text-exito">Conectado</p>
              <p className="mt-1 text-pretty text-texto">La API y la base de datos responden.</p>
            </>
          )}
          {estado.tipo === "error" && (
            <>
              <p className="font-medium text-peligro">{estado.titulo}</p>
              <p className="mt-1 text-pretty break-words text-texto">{estado.descripcion}</p>
            </>
          )}
        </div>
      </div>

      <p className="text-sm text-texto-secundario">
        Endpoint: <code className="font-mono break-all">{URL_API.replace(/\/+$/, "")}/health/</code>
      </p>

      <Boton variante="secundario" onClick={comprobarDeNuevo} disabled={cargando}>
        Comprobar de nuevo
      </Boton>
    </div>
  );
}

function IconoEstado({ tipo }: { tipo: Estado["tipo"] }) {
  const comunes = {
    "aria-hidden": true,
    width: 20,
    height: 20,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 2,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
    className: "mt-0.5 shrink-0",
  };
  if (tipo === "ok") {
    return (
      <svg {...comunes} className={`${comunes.className} text-exito`}>
        <circle cx="12" cy="12" r="9" />
        <path d="m8.5 12.5 2.5 2.5 4.5-5" />
      </svg>
    );
  }
  if (tipo === "error") {
    return (
      <svg {...comunes} className={`${comunes.className} text-peligro`}>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7.5v5" />
        <path d="M12 16.25v.01" />
      </svg>
    );
  }
  return (
    <svg {...comunes} className={`${comunes.className} text-texto-secundario`}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7.5V12l3 2" />
    </svg>
  );
}
