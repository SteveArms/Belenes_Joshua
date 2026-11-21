"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { Button } from "@/components/ui/Button";
import { IconoCamion, IconoTienda } from "@/components/ui/Iconos";
import { pedidos as api } from "@/lib/api/panel";
import { formatearPrecio } from "@/lib/formato";
import { formatearTelefono, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { ConteosPedidos, EstadoPedido, PedidoEnLista } from "@/types/panel";

import { Buscador } from "../Buscador";
import { ChipsFiltro, type OpcionFiltro } from "../ChipsFiltro";
import { EstadoBadge } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { Etiqueta } from "../Etiqueta";
import { EstadoVacio, TablaDatos, type ColumnaTabla } from "../TablaDatos";
import { DetallePedido } from "./DetallePedido";

type Filtro = EstadoPedido | "todos";

const PRINCIPALES: [Filtro, string][] = [
  ["todos", "Todos"],
  ["pendiente", "Pendiente"],
  ["confirmado", "Confirmado"],
  ["pagado", "Pagado"],
  ["entregado", "Entregado"],
  ["cancelado", "Cancelado"],
];
// Los menos frecuentes van en el menú "Más".
const EXTRA: [Filtro, string][] = [
  ["listo_para_recojo", "Listo para recojo"],
  ["enviado", "Enviado"],
  ["vencido", "Vencido"],
];
const ESTADOS = new Set<string>([...PRINCIPALES, ...EXTRA].map(([valor]) => valor));

function opciones(lista: [Filtro, string][], conteos: ConteosPedidos | undefined): OpcionFiltro<Filtro>[] {
  return lista.map(([valor, etiqueta]) => ({ valor, etiqueta, contador: conteos?.[valor] }));
}

const COLUMNAS: ColumnaTabla<PedidoEnLista>[] = [
  {
    clave: "codigo",
    encabezado: "Código",
    celda: (p) => (
      <span className="font-semibold tracking-[0.12em] whitespace-nowrap text-marino-oscuro">{p.codigo}</span>
    ),
  },
  { clave: "cliente", encabezado: "Cliente", celda: (p) => p.nombre_completo },
  {
    clave: "telefono",
    encabezado: "Teléfono",
    celda: (p) => <span className="whitespace-nowrap tabular-nums">{formatearTelefono(p.telefono)}</span>,
  },
  {
    clave: "entrega",
    encabezado: "Entrega",
    celda: (p) => (
      <span className="inline-flex items-center gap-2 whitespace-nowrap">
        {p.metodo_entrega === "envio_domicilio" ? (
          <IconoCamion tamano={18} className="text-marino-oscuro" />
        ) : (
          <IconoTienda tamano={18} className="text-dorado-oscuro" />
        )}
        {p.metodo_entrega === "envio_domicilio" ? "Envío a domicilio" : "Recojo en local"}
      </span>
    ),
  },
  { clave: "estado", encabezado: "Estado", celda: (p) => <EstadoBadge estado={p.estado} /> },
  {
    clave: "total",
    encabezado: "Total",
    alFinal: true,
    celda: (p) => (
      <span className="font-semibold whitespace-nowrap text-dorado-oscuro">{formatearPrecio(p.total)}</span>
    ),
  },
];

function textoMostrando(mostrados: number, total: number) {
  if (total === mostrados) return mostrados === 1 ? "Mostrando 1 pedido" : `Mostrando ${mostrados} pedidos`;
  return `Mostrando ${mostrados} de ${total} pedidos`;
}

export function PaginaPedidos() {
  const parametros = useSearchParams();
  const router = useRouter();
  const ruta = usePathname();

  const estadoUrl = parametros.get("estado") ?? "todos";
  const estado: Filtro = ESTADOS.has(estadoUrl) ? (estadoUrl as Filtro) : "todos";
  const busqueda = parametros.get("q") ?? "";
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const codigo = parametros.get("pedido");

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

  const lista = useConsulta(`${estado}|${busqueda}|${pagina}`, (signal) =>
    api.listarPedidos(
      { estado: estado === "todos" ? undefined : estado, q: busqueda, pagina },
      { signal },
    ),
  );
  const conteos = lista.ultimos?.conteos;
  const conFiltros = estado !== "todos" || busqueda !== "";

  function seleccionar(pedido: PedidoEnLista) {
    // Con historial: en móvil, "atrás" vuelve a la lista.
    navegar({ pedido: pedido.codigo }, true);
    if (window.matchMedia("(width < 80rem)").matches) window.scrollTo({ top: 0 });
  }

  return (
    <div className="flex flex-col gap-8">
      <h1 className="sr-only">Pedidos</h1>

      <div className={`flex flex-wrap items-center justify-between gap-4 ${codigo ? "max-xl:hidden" : ""}`}>
        <ChipsFiltro
          etiqueta="Filtrar por estado"
          opciones={opciones(PRINCIPALES, conteos)}
          opcionesExtra={opciones(EXTRA, conteos)}
          seleccionada={estado}
          alCambiar={(valor) => navegar({ estado: valor === "todos" ? null : valor, pagina: null })}
        />
        <Buscador
          key={busqueda}
          etiqueta="Buscar pedidos"
          placeholder="Buscar por código, cliente o teléfono…"
          valorInicial={busqueda}
          alBuscar={(texto) => navegar({ q: texto, pagina: null })}
          className="w-full sm:w-96"
        />
      </div>

      <div className="grid grid-cols-1 items-start gap-8 xl:grid-cols-[minmax(0,1fr)_30rem]">
        <div className={`min-w-0 ${codigo ? "max-xl:hidden" : ""}`}>
          {lista.error ? (
            <EstadoError
              mensaje={mensajeDeError(lista.error, "No se pudieron cargar los pedidos.")}
              alReintentar={lista.recargar}
            />
          ) : (
            <TablaDatos
              titulo="Pedidos recientes"
              columnas={COLUMNAS}
              filas={lista.datos?.results ?? []}
              claveFila={(p) => p.codigo}
              cargando={lista.cargando && !lista.datos}
              resaltado="crema"
              seleccionada={codigo}
              alSeleccionar={seleccionar}
              etiquetaSeleccion={(p) => `Ver el detalle del pedido ${p.codigo}`}
              cabecera={
                <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
                  <div>
                    <Etiqueta destello={false}>Registro de campaña</Etiqueta>
                    <h2 className="mt-2 font-serif text-3xl leading-tight font-medium text-marino-oscuro">
                      Pedidos Recientes
                    </h2>
                  </div>
                  {lista.datos && (
                    <p role="status" className="text-tinta">
                      {textoMostrando(lista.datos.results.length, lista.datos.count)}
                    </p>
                  )}
                </div>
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
                    titulo="No hay pedidos con estos filtros"
                    descripcion={busqueda ? `Nada coincide con «${busqueda}».` : undefined}
                    accion={
                      <Button variante="outline" onClick={() => navegar({ estado: null, q: null, pagina: null })}>
                        Quitar filtros
                      </Button>
                    }
                  />
                ) : (
                  <EstadoVacio
                    titulo="Aún no hay pedidos"
                    descripcion="Cuando un cliente haga un pedido en la tienda, aparecerá aquí."
                  />
                )
              }
            />
          )}
        </div>

        <div className={`min-w-0 ${codigo ? "" : "max-xl:hidden"}`}>
          {codigo ? (
            <DetallePedido
              key={codigo}
              codigo={codigo}
              alVolver={() => navegar({ pedido: null })}
              alCambiarEstado={lista.recargar}
            />
          ) : (
            <div className="rounded-lg border border-transparent bg-blanco px-6 py-14 shadow-tarjeta lg:sticky lg:top-6">
              <EstadoVacio
                titulo="Ningún pedido seleccionado"
                descripcion="Elige un pedido de la lista para ver sus piezas, totales y estado."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
