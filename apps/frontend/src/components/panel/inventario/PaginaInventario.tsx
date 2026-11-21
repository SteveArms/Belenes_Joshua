"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState, type ReactNode } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { Button } from "@/components/ui/Button";
import { IconoAlerta, IconoArchivo, IconoCerrar, IconoEmblema, IconoMas } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { inventario as api } from "@/lib/api/panel";
import { tieneCapacidad } from "@/lib/panel/acceso";
import { formatearFechaHoraCorta, formatearHora, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { FiltroEstadoStock, Movimiento, StockPanel, TipoMovimiento } from "@/types/panel";

import { Buscador } from "../Buscador";
import { ChipsFiltro } from "../ChipsFiltro";
import { EncabezadoPagina } from "../EncabezadoPagina";
import { Insignia, type TonoInsignia } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { SelectFiltro } from "../SelectFiltro";
import { EstadoVacio, TablaDatos, type ColumnaTabla } from "../TablaDatos";
import { ModalAjuste, ModalEntrada } from "./ModalesStock";

type Filtro = FiltroEstadoStock | "todos";
type Modal = { tipo: "entrada" | "ajuste"; stock: StockPanel } | null;

const ESTADO: Record<StockPanel["estado"], { texto: string; tono: TonoInsignia }> = {
  ok: { texto: "OK", tono: "exito" },
  stock_bajo: { texto: "Stock bajo", tono: "aviso" },
  agotado: { texto: "Agotado", tono: "peligro" },
};

const TIPOS: Record<TipoMovimiento, { tono: TonoInsignia; signo: "+" | "−" | "" }> = {
  entrada: { tono: "exito", signo: "+" },
  devolucion: { tono: "exito", signo: "+" },
  ajuste_positivo: { tono: "info", signo: "+" },
  ajuste_negativo: { tono: "aviso", signo: "−" },
  venta: { tono: "info", signo: "−" },
  // Reservar y liberar no cambian lo disponible, solo lo que se puede vender.
  reserva: { tono: "neutro", signo: "" },
  liberacion_reserva: { tono: "neutro", signo: "" },
};

function Miniatura({ url }: { url: string | null }) {
  return (
    <div className="relative size-14 shrink-0 overflow-hidden rounded-sm bg-crema">
      {url ? (
        <ImagenCloudinary src={url} alt="" fill sizes="3.5rem" className="object-cover outline -outline-offset-1 outline-black/10" />
      ) : (
        <span className="flex size-full items-center justify-center text-dorado">
          <IconoEmblema tamano={22} />
        </span>
      )}
    </div>
  );
}

function TarjetaAlerta({
  tono,
  etiqueta,
  valor,
  nota,
  icono,
}: {
  tono: "peligro" | "aviso";
  etiqueta: string;
  valor: number;
  nota: string;
  icono: ReactNode;
}) {
  const peligro = tono === "peligro";
  return (
    <section
      className={`flex items-center justify-between gap-4 rounded-lg border border-transparent border-e-4 bg-blanco p-6 shadow-tarjeta xl:p-8 ${
        peligro ? "border-e-peligro" : "border-e-dorado"
      }`}
    >
      <div className="min-w-0">
        <h2 className="flex items-center gap-2 text-sm font-semibold tracking-[0.12em] text-tinta uppercase">
          <span aria-hidden className={`size-2 rounded-full ${peligro ? "bg-peligro" : "bg-dorado"}`} />
          {etiqueta}
        </h2>
        <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2">
          <p className={`font-serif text-5xl leading-none font-medium tabular-nums ${peligro ? "text-peligro" : "text-dorado-oscuro"}`}>
            {valor}
          </p>
          <Insignia tono={peligro ? "peligro" : "aviso"} multilinea>
            {nota}
          </Insignia>
        </div>
      </div>
      <span
        aria-hidden
        className={`inline-flex size-14 shrink-0 items-center justify-center rounded-lg max-sm:hidden ${
          peligro ? "bg-peligro-suave text-peligro" : "bg-dorado-suave/60 text-dorado-oscuro"
        }`}
      >
        {icono}
      </span>
    </section>
  );
}

export function PaginaInventario() {
  const parametros = useSearchParams();
  const router = useRouter();
  const ruta = usePathname();
  const { usuario } = useAuth();
  const puedeEditar = tieneCapacidad(usuario?.capacidades, "inventario.gestionar");
  const vista = parametros.get("vista") === "movimientos" ? "movimientos" : "existencias";

  function navegar(cambios: Record<string, string | null>) {
    const nuevos = new URLSearchParams(parametros);
    for (const [clave, valor] of Object.entries(cambios)) {
      if (valor === null || valor === "") nuevos.delete(clave);
      else nuevos.set(clave, valor);
    }
    router.replace(nuevos.size ? `${ruta}?${nuevos}` : ruta, { scroll: false });
  }

  const resumen = useConsulta("resumen", (signal) => api.obtenerResumen({ signal }));
  const [version, setVersion] = useState(0);
  const alGuardar = () => {
    resumen.recargar();
    setVersion((valor) => valor + 1);
  };

  return (
    <div className="flex flex-col gap-8">
      <EncabezadoPagina
        grande
        destello={false}
        etiqueta={
          <>
            Control de taller <span aria-hidden>✦</span> <span className="text-marino-oscuro">Almacén central</span>
          </>
        }
        titulo="Inventario de Piezas"
        acciones={
          resumen.recibidoEn && (
            <p role="status" className="flex items-center gap-2 text-tinta tabular-nums">
              Última actualización hoy · {formatearHora(resumen.recibidoEn)}
              <span aria-hidden className="size-2 rounded-full bg-dorado" />
            </p>
          )
        }
      />

      {!puedeEditar && (
        <p className="flex gap-3 rounded-md bg-dorado-suave/40 p-4 text-pretty text-dorado-oscuro">
          <IconoAlerta tamano={20} className="mt-0.5 shrink-0" />
          Tu rol puede ver el stock, pero no modificarlo.
        </p>
      )}

      {resumen.datos && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <TarjetaAlerta
            tono="peligro"
            etiqueta="Productos agotados"
            valor={resumen.datos.agotados}
            nota="Requieren reposición urgente"
            icono={<IconoCerrar tamano={26} />}
          />
          <TarjetaAlerta
            tono="aviso"
            etiqueta="Stock bajo"
            valor={resumen.datos.stock_bajo}
            nota="Por debajo del mínimo establecido"
            icono={<IconoArchivo tamano={26} />}
          />
        </div>
      )}

      <nav aria-label="Vistas del inventario" className="flex gap-1 border-b border-linea sm:gap-2">
        {(
          [
            ["existencias", "Existencias"],
            ["movimientos", "Movimientos"],
          ] as const
        ).map(([valor, texto]) => {
          const activa = vista === valor;
          const destino = new URLSearchParams(valor === "movimientos" ? { vista: "movimientos" } : {});
          return (
            <Link
              key={valor}
              href={destino.size ? `${ruta}?${destino}` : ruta}
              aria-current={activa ? "page" : undefined}
              className={`-mb-px inline-flex min-h-11 items-center border-b-2 px-3 text-sm sm:px-4 font-semibold tracking-[0.12em] uppercase transition-colors duration-150 ${
                activa ? "border-dorado-oscuro text-marino-oscuro" : "border-transparent text-tinta hover:text-marino-oscuro"
              }`}
            >
              {texto}
            </Link>
          );
        })}
      </nav>

      {vista === "existencias" ? (
        <Existencias
          key={version}
          puedeEditar={puedeEditar}
          conteos={resumen.datos}
          navegar={navegar}
          alGuardar={alGuardar}
        />
      ) : (
        <Movimientos key={version} navegar={navegar} />
      )}
    </div>
  );
}

interface PropsExistencias {
  puedeEditar: boolean;
  conteos: { total_variantes: number; stock_bajo: number; agotados: number } | null;
  navegar: (cambios: Record<string, string | null>) => void;
  alGuardar: () => void;
}

function Existencias({ puedeEditar, conteos, navegar, alGuardar }: PropsExistencias) {
  const parametros = useSearchParams();
  const estadoUrl = parametros.get("estado");
  const estado: Filtro = estadoUrl === "bajo" || estadoUrl === "agotado" || estadoUrl === "ok" ? estadoUrl : "todos";
  const busqueda = parametros.get("q") ?? "";
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const varianteUrl = Number(parametros.get("variante")) || null;
  const [modal, setModal] = useState<Modal>(null);
  const [reponerCerrado, setReponerCerrado] = useState<number | null>(null);

  const filtros = { estado: estado === "todos" ? undefined : estado, q: busqueda, pagina };
  const lista = useConsulta(JSON.stringify(filtros), (signal) => api.listarStock(filtros, { signal }));

  // Desde "Reponer" en el inicio: abre la entrada de esa variante.
  const desdeReponer = useConsulta(puedeEditar && varianteUrl ? `variante:${varianteUrl}` : null, (signal) =>
    api.listarStock({ variante: varianteUrl ?? undefined }, { signal }),
  );
  const stockReponer = desdeReponer.datos?.results[0];
  const abrirReponer = stockReponer && reponerCerrado !== stockReponer.variante_id;
  const modalActivo: Modal = modal ?? (abrirReponer ? { tipo: "entrada", stock: stockReponer } : null);

  function cerrarModal(guardado: boolean) {
    setModal(null);
    if (varianteUrl) {
      setReponerCerrado(varianteUrl);
      navegar({ variante: null });
    }
    if (guardado) {
      lista.recargar();
      alGuardar();
    }
  }

  const columnas: ColumnaTabla<StockPanel>[] = [
    {
      clave: "producto",
      encabezado: "Producto",
      celda: (s) => (
        <div className="flex min-w-56 items-center gap-4">
          <Miniatura url={s.imagen_url} />
          <div className="min-w-0">
            <p className="text-lg font-medium text-marino-oscuro">{s.producto ?? `Variante ${s.variante_id}`}</p>
            {s.sku && <p className="mt-0.5 text-xs font-medium tracking-[0.12em] text-tinta uppercase">SKU: {s.sku}</p>}
          </div>
        </div>
      ),
    },
    {
      clave: "tamano",
      encabezado: "Tamaño",
      celda: (s) => <span className="rounded-sm bg-crema px-2.5 py-1 text-sm whitespace-nowrap">{s.tamano ?? "—"}</span>,
    },
    { clave: "disponible", encabezado: "Disponible", alFinal: true, celda: (s) => <span className="font-serif text-xl text-marino-oscuro">{s.disponible}</span> },
    { clave: "reservado", encabezado: "Reservado", alFinal: true, celda: (s) => s.reservado },
    { clave: "minimo", encabezado: "Mínimo", alFinal: true, celda: (s) => s.umbral_stock_bajo },
    {
      clave: "estado",
      encabezado: "Estado",
      celda: (s) => (
        <Insignia tono={ESTADO[s.estado].tono} punto>
          {ESTADO[s.estado].texto}
        </Insignia>
      ),
    },
  ];
  if (puedeEditar) {
    columnas.push({
      clave: "acciones",
      encabezado: "Acciones",
      celda: (s) => (
        <div className="flex w-36 flex-col items-stretch gap-1">
          <Button
            tamano="sm"
            variante={s.estado === "agotado" ? "primario" : "outline"}
            onClick={() => setModal({ tipo: "entrada", stock: s })}
            aria-label={`Registrar entrada de ${s.producto ?? "la variante"} ${s.tamano ?? ""}`}
            className="py-1.5 leading-tight"
          >
            <IconoMas tamano={16} />
            Registrar entrada
          </Button>
          <button
            type="button"
            onClick={() => setModal({ tipo: "ajuste", stock: s })}
            aria-label={`Ajustar stock de ${s.producto ?? "la variante"} ${s.tamano ?? ""}`}
            className="inline-flex min-h-9 items-center justify-center rounded-sm px-3 text-sm font-semibold text-dorado-oscuro transition-colors duration-150 hover:bg-crema"
          >
            Ajustar
          </button>
        </div>
      ),
    });
  }

  return (
    <>
      <div className="flex flex-wrap items-center gap-4 rounded-lg border border-transparent bg-blanco p-5 shadow-tarjeta">
        <Buscador
          key={busqueda}
          variante="relleno"
          etiqueta="Buscar en el inventario"
          placeholder="Buscar por nombre del producto, tamaño o SKU…"
          valorInicial={busqueda}
          alBuscar={(texto) => navegar({ q: texto, pagina: null })}
          className="w-full sm:w-auto sm:min-w-64 sm:flex-1"
        />
        <ChipsFiltro
          etiqueta="Filtrar por estado"
          seleccionada={estado}
          alCambiar={(valor) => navegar({ estado: valor === "todos" ? null : valor, pagina: null })}
          opciones={[
            { valor: "todos", etiqueta: "Todos", contador: conteos?.total_variantes },
            { valor: "bajo", etiqueta: "Stock bajo", contador: conteos?.stock_bajo },
            { valor: "agotado", etiqueta: "Agotado", contador: conteos?.agotados },
            { valor: "ok", etiqueta: "OK" },
          ]}
        />
      </div>

      {lista.error ? (
        <EstadoError mensaje={mensajeDeError(lista.error, "No se pudo cargar el inventario.")} alReintentar={lista.recargar} />
      ) : (
        <TablaDatos
          titulo="Existencias por producto y tamaño"
          columnas={columnas}
          filas={lista.datos?.results ?? []}
          claveFila={(s) => s.variante_id}
          cargando={!lista.datos}
          pie={
            lista.datos && (
              <span role="status">
                {lista.datos.count === 1 ? "1 tamaño" : `${lista.datos.count} tamaños`}
              </span>
            )
          }
          paginacion={
            lista.datos
              ? { pagina: lista.datos.pagina, totalPaginas: lista.datos.total_paginas, alCambiar: (n) => navegar({ pagina: String(n) }) }
              : undefined
          }
          vacio={
            busqueda || estado !== "todos" ? (
              <EstadoVacio
                titulo="Nada coincide con estos filtros"
                accion={
                  <Button variante="outline" onClick={() => navegar({ q: null, estado: null, pagina: null })}>
                    Quitar filtros
                  </Button>
                }
              />
            ) : (
              <EstadoVacio
                titulo="Aún no hay productos en el inventario"
                descripcion="Cuando crees productos con sus tamaños, aparecerán aquí con stock en 0."
              />
            )
          }
        />
      )}

      {modalActivo?.tipo === "entrada" && (
        <ModalEntrada
          key={modalActivo.stock.variante_id}
          stock={modalActivo.stock}
          alCerrar={() => cerrarModal(false)}
          alGuardar={() => cerrarModal(true)}
        />
      )}
      {modalActivo?.tipo === "ajuste" && (
        <ModalAjuste
          key={modalActivo.stock.variante_id}
          stock={modalActivo.stock}
          alCerrar={() => cerrarModal(false)}
          alGuardar={() => cerrarModal(true)}
        />
      )}
    </>
  );
}

const NOMBRES_TIPO: Record<TipoMovimiento, string> = {
  entrada: "Entradas",
  venta: "Ventas",
  ajuste_positivo: "Ajustes positivos",
  ajuste_negativo: "Ajustes negativos",
  reserva: "Reservas",
  liberacion_reserva: "Liberaciones de reserva",
  devolucion: "Devoluciones",
};

function Movimientos({ navegar }: { navegar: (cambios: Record<string, string | null>) => void }) {
  const parametros = useSearchParams();
  const tipoUrl = parametros.get("tipo") ?? "";
  const tipo = tipoUrl in NOMBRES_TIPO ? (tipoUrl as TipoMovimiento) : undefined;
  const busqueda = parametros.get("q") ?? "";
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const filtros = { tipo, q: busqueda, pagina };
  const lista = useConsulta(JSON.stringify(filtros), (signal) => api.listarMovimientos(filtros, { signal }));

  const columnas: ColumnaTabla<Movimiento>[] = [
    {
      clave: "fecha",
      encabezado: "Fecha",
      celda: (m) => <span className="whitespace-nowrap tabular-nums">{formatearFechaHoraCorta(m.fecha)}</span>,
    },
    {
      clave: "producto",
      encabezado: "Producto",
      celda: (m) => (
        <div className="min-w-52">
          <p className="font-medium text-marino-oscuro">{m.producto ?? `Variante ${m.variante_id}`}</p>
          {m.tamano && <p className="text-sm">{m.tamano}</p>}
        </div>
      ),
    },
    { clave: "tipo", encabezado: "Tipo", celda: (m) => <Insignia tono={TIPOS[m.tipo].tono}>{m.tipo_nombre}</Insignia> },
    {
      clave: "cantidad",
      encabezado: "Cantidad",
      alFinal: true,
      celda: (m) => (
        <span className="font-semibold whitespace-nowrap text-marino-oscuro">
          {TIPOS[m.tipo].signo}
          {m.cantidad}
        </span>
      ),
    },
    { clave: "resultante", encabezado: "Quedan", alFinal: true, celda: (m) => m.stock_resultante },
    {
      clave: "motivo",
      encabezado: "Motivo o referencia",
      celda: (m) => <span className="block max-w-64 text-pretty">{m.motivo || m.referencia || "—"}</span>,
    },
    {
      clave: "usuario",
      encabezado: "Hecho por",
      celda: (m) => <span className="block max-w-48 truncate" title={m.usuario ?? undefined}>{m.usuario ?? "Sistema"}</span>,
    },
  ];

  return (
    <>
      <div className="flex flex-wrap items-center gap-4 rounded-lg border border-transparent bg-blanco p-5 shadow-tarjeta">
        <Buscador
          key={busqueda}
          variante="relleno"
          etiqueta="Buscar movimientos"
          placeholder="Buscar por producto o SKU…"
          valorInicial={busqueda}
          alBuscar={(texto) => navegar({ q: texto, pagina: null })}
          className="w-full sm:w-auto sm:min-w-64 sm:flex-[2]"
        />
        <SelectFiltro
          etiqueta="Tipo"
          value={tipo ?? ""}
          onChange={(evento) => navegar({ tipo: evento.target.value, pagina: null })}
          className="w-full sm:w-auto sm:min-w-64 sm:flex-1"
        >
          <option value="">Todos</option>
          {Object.entries(NOMBRES_TIPO).map(([valor, texto]) => (
            <option key={valor} value={valor}>
              {texto}
            </option>
          ))}
        </SelectFiltro>
      </div>

      {lista.error ? (
        <EstadoError mensaje={mensajeDeError(lista.error, "No se pudo cargar el historial.")} alReintentar={lista.recargar} />
      ) : (
        <TablaDatos
          titulo="Historial de movimientos de inventario"
          columnas={columnas}
          filas={lista.datos?.results ?? []}
          claveFila={(m) => m.id}
          cargando={!lista.datos}
          pie={lista.datos && <span role="status">{lista.datos.count === 1 ? "1 movimiento" : `${lista.datos.count} movimientos`}</span>}
          paginacion={
            lista.datos
              ? { pagina: lista.datos.pagina, totalPaginas: lista.datos.total_paginas, alCambiar: (n) => navegar({ pagina: String(n) }) }
              : undefined
          }
          vacio={
            <EstadoVacio
              titulo={busqueda || tipo ? "Ningún movimiento coincide" : "Aún no hay movimientos"}
              descripcion={busqueda || tipo ? undefined : "Las entradas, ventas y ajustes aparecerán aquí."}
            />
          }
        />
      )}
    </>
  );
}
