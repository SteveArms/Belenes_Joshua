"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { Button } from "@/components/ui/Button";
import { contacto as api } from "@/lib/api/panel";
import { formatearFechaHoraCorta, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import { ASUNTOS } from "@/lib/validacion/contacto";
import type { AsuntoContacto } from "@/types/contacto";
import type { ConteosMensajes, EstadoMensaje, MensajeEnLista } from "@/types/panel";

import { Buscador } from "../Buscador";
import { ChipsFiltro, type OpcionFiltro } from "../ChipsFiltro";
import { EncabezadoPagina } from "../EncabezadoPagina";
import { EstadoMensajeBadge } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { SelectFiltro } from "../SelectFiltro";
import { EstadoVacio, TablaDatos, type ColumnaTabla } from "../TablaDatos";
import { DetalleMensaje } from "./DetalleMensaje";

type Filtro = EstadoMensaje | "todos";

const FILTROS: [Filtro, string][] = [
  ["todos", "Todos"],
  ["nuevo", "Nuevos"],
  ["en_atencion", "En atención"],
  ["respondido", "Respondidos"],
  ["archivado", "Archivados"],
];
const ESTADOS = new Set<string>(FILTROS.map(([valor]) => valor));
const VALORES_ASUNTO = new Set<string>(ASUNTOS.map(({ valor }) => valor));

function opciones(conteos: ConteosMensajes | undefined): OpcionFiltro<Filtro>[] {
  return FILTROS.map(([valor, etiqueta]) => ({ valor, etiqueta, contador: conteos?.[valor] }));
}

const negrita = (m: MensajeEnLista) => (m.estado === "nuevo" ? "font-semibold text-marino-oscuro" : "");

const COLUMNAS: ColumnaTabla<MensajeEnLista>[] = [
  {
    clave: "remitente",
    encabezado: "Nombre",
    celda: (m) => <span className={`line-clamp-2 min-w-28 max-w-48 ${negrita(m)}`}>{m.nombre}</span>,
  },
  {
    clave: "asunto",
    encabezado: "Asunto",
    celda: (m) => <span className={`block min-w-28 text-pretty ${negrita(m)}`}>{m.asunto_nombre}</span>,
  },
  {
    clave: "mensaje",
    encabezado: "Mensaje",
    secundaria: true,
    celda: (m) => (
      <span className={`line-clamp-2 min-w-48 max-w-96 ${negrita(m)}`} title={m.extracto}>
        {m.extracto}
      </span>
    ),
  },
  {
    clave: "fecha",
    encabezado: "Fecha",
    celda: (m) => (
      <span className={`whitespace-nowrap tabular-nums ${negrita(m)}`}>{formatearFechaHoraCorta(m.fecha_creacion)}</span>
    ),
  },
  { clave: "estado", encabezado: "Estado", celda: (m) => <EstadoMensajeBadge estado={m.estado} /> },
];

function textoMostrando(mostrados: number, total: number) {
  if (total === mostrados) return mostrados === 1 ? "Mostrando 1 mensaje" : `Mostrando ${mostrados} mensajes`;
  return `Mostrando ${mostrados} de ${total} mensajes`;
}

export function PaginaMensajes() {
  const parametros = useSearchParams();
  const router = useRouter();
  const ruta = usePathname();

  const estadoUrl = parametros.get("estado") ?? "todos";
  const estado: Filtro = ESTADOS.has(estadoUrl) ? (estadoUrl as Filtro) : "todos";
  const asuntoUrl = parametros.get("asunto") ?? "";
  const asunto = VALORES_ASUNTO.has(asuntoUrl) ? (asuntoUrl as AsuntoContacto) : undefined;
  const busqueda = parametros.get("q") ?? "";
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const seleccionado = Number(parametros.get("mensaje")) || null;

  function navegar(cambios: Record<string, string | null>, conHistorial = false) {
    const nuevos = new URLSearchParams(parametros);
    for (const [clave, valor] of Object.entries(cambios)) {
      if (valor === null || valor === "") nuevos.delete(clave);
      else nuevos.set(clave, valor);
    }
    const destino = nuevos.size ? `${ruta}?${nuevos}` : ruta;
    if (conHistorial) router.push(destino, { scroll: false });
    else router.replace(destino, { scroll: false });
  }

  const lista = useConsulta(`${estado}|${asunto ?? ""}|${busqueda}|${pagina}`, (signal) =>
    api.listarMensajes(
      { estado: estado === "todos" ? undefined : estado, asunto, q: busqueda, pagina },
      { signal },
    ),
  );
  const conFiltros = estado !== "todos" || asunto !== undefined || busqueda !== "";

  function seleccionar(mensaje: MensajeEnLista) {
    navegar({ mensaje: String(mensaje.id) }, true);
    if (window.matchMedia("(width < 96rem)").matches) window.scrollTo({ top: 0 });
  }

  return (
    <div className="flex flex-col gap-8">
      <div className={`flex flex-col gap-6 ${seleccionado ? "max-2xl:hidden" : ""}`}>
        <EncabezadoPagina
          etiqueta="Bandeja de contacto"
          titulo="Mensajes"
          descripcion="Responde las consultas que llegan desde el formulario de contacto."
          acciones={
            <Buscador
              key={busqueda}
              etiqueta="Buscar mensajes"
              placeholder="Nombre o email…"
              valorInicial={busqueda}
              alBuscar={(texto) => navegar({ q: texto, pagina: null })}
              className="w-full sm:w-96"
            />
          }
        />
        <div className="flex flex-wrap items-center justify-between gap-4">
          <ChipsFiltro
            etiqueta="Filtrar por estado"
            opciones={opciones(lista.ultimos?.conteos)}
            seleccionada={estado}
            alCambiar={(valor) => navegar({ estado: valor === "todos" ? null : valor, pagina: null })}
          />
          <SelectFiltro
            etiqueta="Asunto"
            value={asunto ?? ""}
            onChange={(evento) => navegar({ asunto: evento.target.value, pagina: null })}
            className="w-full sm:w-auto"
          >
            <option value="">Todos</option>
            {ASUNTOS.map(({ valor, etiqueta }) => (
              <option key={valor} value={valor}>
                {etiqueta}
              </option>
            ))}
          </SelectFiltro>
        </div>
      </div>

      <div className="grid grid-cols-1 items-start gap-8 2xl:grid-cols-[minmax(0,1fr)_28rem]">
        <div className={`min-w-0 ${seleccionado ? "max-2xl:hidden" : ""}`}>
          {lista.error ? (
            <EstadoError
              mensaje={mensajeDeError(lista.error, "No se pudieron cargar los mensajes.")}
              alReintentar={lista.recargar}
            />
          ) : (
            <TablaDatos
              titulo="Mensajes de contacto"
              columnas={COLUMNAS}
              filas={lista.datos?.results ?? []}
              claveFila={(m) => m.id}
              cargando={lista.cargando && !lista.datos}
              resaltado="crema"
              compacta={seleccionado !== null}
              seleccionada={seleccionado}
              alSeleccionar={seleccionar}
              etiquetaSeleccion={(m) =>
                `${m.estado === "nuevo" ? "Mensaje nuevo de" : "Mensaje de"} ${m.nombre}: ${m.asunto_nombre}`
              }
              pie={
                lista.datos && (
                  <span role="status">{textoMostrando(lista.datos.results.length, lista.datos.count)}</span>
                )
              }
              paginacion={
                lista.datos
                  ? {
                      pagina: lista.datos.pagina,
                      totalPaginas: lista.datos.total_paginas,
                      alCambiar: (nueva) => navegar({ pagina: String(nueva) }),
                    }
                  : undefined
              }
              vacio={
                conFiltros ? (
                  <EstadoVacio
                    titulo="No hay mensajes con estos filtros"
                    descripcion={busqueda ? `Nada coincide con «${busqueda}».` : undefined}
                    accion={
                      <Button
                        variante="outline"
                        onClick={() => navegar({ estado: null, asunto: null, q: null, pagina: null })}
                      >
                        Quitar filtros
                      </Button>
                    }
                  />
                ) : (
                  <EstadoVacio
                    titulo="Aún no hay mensajes"
                    descripcion="Cuando alguien escriba desde la página de contacto, aparecerá aquí."
                  />
                )
              }
            />
          )}
        </div>

        <div className={`min-w-0 ${seleccionado ? "" : "max-2xl:hidden"}`}>
          {seleccionado ? (
            <DetalleMensaje
              key={seleccionado}
              id={seleccionado}
              alVolver={() => navegar({ mensaje: null })}
              alCambiar={lista.recargar}
            />
          ) : (
            <div className="rounded-lg border border-transparent bg-blanco px-6 py-14 shadow-tarjeta 2xl:sticky 2xl:top-24">
              <EstadoVacio
                titulo="Ningún mensaje seleccionado"
                descripcion="Elige un mensaje de la lista para leerlo y responder."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
