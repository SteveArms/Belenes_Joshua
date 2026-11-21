"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { Button } from "@/components/ui/Button";
import { clientes as api } from "@/lib/api/panel";
import { formatearTelefonoPeru, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { Cliente } from "@/types/panel";

import { Buscador } from "../Buscador";
import { EncabezadoPagina } from "../EncabezadoPagina";
import { EstadoError } from "../EstadoError";
import { EstadoVacio, TablaDatos, type ColumnaTabla } from "../TablaDatos";
import { DetalleCliente } from "./DetalleCliente";

const registrados = (n: number) => (n === 1 ? "1 cliente registrado" : `${n} clientes registrados`);

export function PaginaClientes() {
  const parametros = useSearchParams();
  const router = useRouter();
  const ruta = usePathname();
  const busqueda = parametros.get("q") ?? "";
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const seleccionado = Number(parametros.get("cliente")) || null;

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

  const filtros = { q: busqueda, pagina };
  const lista = useConsulta(JSON.stringify(filtros), (signal) => api.listarClientes(filtros, { signal }));
  const total = lista.ultimos?.total_registrados;

  const columnas: ColumnaTabla<Cliente>[] = [
    {
      clave: "nombre",
      encabezado: "Nombre del cliente",
      celda: (c) => (
        <span className="flex items-center gap-3">
          <span
            aria-hidden
            className={`inline-flex size-10 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
              c.id === seleccionado ? "bg-marino-oscuro text-blanco" : "bg-linea/70 text-marino-oscuro"
            }`}
          >
            {c.iniciales}
          </span>
          <span className="text-lg text-marino-oscuro">{c.nombre}</span>
        </span>
      ),
    },
    {
      clave: "email",
      encabezado: "Email",
      celda: (c) => (
        <span className="block max-w-56 truncate" title={c.email}>
          {c.email}
        </span>
      ),
    },
    {
      clave: "telefono",
      encabezado: "Teléfono",
      celda: (c) => <span className="whitespace-nowrap tabular-nums">{c.telefono ? formatearTelefonoPeru(c.telefono) : "—"}</span>,
    },
  ];

  function seleccionar(cliente: Cliente) {
    navegar({ cliente: String(cliente.id) }, true);
    if (window.matchMedia("(width < 80rem)").matches) window.scrollTo({ top: 0 });
  }

  return (
    <div className="flex flex-col gap-8">
      <div className={seleccionado ? "max-xl:hidden" : ""}>
        <EncabezadoPagina
          grande
          etiqueta={
            <>
              Directorio de coleccionistas
              {total !== undefined && (
                <>
                  <span aria-hidden>·</span>
                  <span className="text-marino-oscuro">{registrados(total)}</span>
                </>
              )}
            </>
          }
          titulo="Clientes"
          acciones={
            <Buscador
              key={busqueda}
              etiqueta="Buscar clientes"
              placeholder="Buscar por nombre, email o teléfono…"
              valorInicial={busqueda}
              alBuscar={(texto) => navegar({ q: texto, pagina: null })}
              className="w-full sm:w-[30rem]"
            />
          }
        />
      </div>

      <div className="grid grid-cols-1 items-start gap-8 xl:grid-cols-[minmax(0,1fr)_28rem]">
        <div className={`min-w-0 ${seleccionado ? "max-xl:hidden" : ""}`}>
          {lista.error ? (
            <EstadoError mensaje={mensajeDeError(lista.error, "No se pudieron cargar los clientes.")} alReintentar={lista.recargar} />
          ) : (
            <TablaDatos
              titulo="Clientes registrados"
              columnas={columnas}
              filas={lista.datos?.results ?? []}
              claveFila={(c) => c.id}
              cargando={!lista.datos}
              seleccionada={seleccionado}
              alSeleccionar={seleccionar}
              etiquetaSeleccion={(c) => `Ver el historial de ${c.nombre}`}
              cabecera={
                <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
                  <h2 className="text-sm font-semibold tracking-[0.12em] text-marino-oscuro uppercase">Registro de clientes</h2>
                  {lista.datos && (
                    <span role="status" className="rounded-full bg-dorado-suave px-3 py-0.5 text-xs font-semibold tracking-[0.1em] text-dorado-oscuro uppercase">
                      {lista.datos.results.length} mostrados
                    </span>
                  )}
                  <p className="text-tinta">Selecciona un cliente para ver su historial</p>
                </div>
              }
              paginacion={
                lista.datos
                  ? { pagina: lista.datos.pagina, totalPaginas: lista.datos.total_paginas, alCambiar: (n) => navegar({ pagina: String(n) }) }
                  : undefined
              }
              vacio={
                busqueda ? (
                  <EstadoVacio
                    titulo="Ningún cliente coincide"
                    descripcion={`Nada coincide con «${busqueda}».`}
                    accion={
                      <Button variante="outline" onClick={() => navegar({ q: null, pagina: null })}>
                        Quitar búsqueda
                      </Button>
                    }
                  />
                ) : (
                  <EstadoVacio
                    titulo="Aún no hay clientes registrados"
                    descripcion="Cuando alguien cree su cuenta en la tienda, aparecerá aquí."
                  />
                )
              }
            />
          )}
        </div>

        <div className={`min-w-0 ${seleccionado ? "" : "max-xl:hidden"}`}>
          {seleccionado ? (
            <DetalleCliente key={seleccionado} id={seleccionado} alVolver={() => navegar({ cliente: null })} />
          ) : (
            <div className="rounded-lg border border-transparent bg-blanco px-6 py-14 shadow-tarjeta lg:sticky lg:top-6">
              <EstadoVacio
                titulo="Ningún cliente seleccionado"
                descripcion="Elige un cliente de la lista para ver su contacto, compras e historial."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
