"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";

import { useAuth } from "@/components/auth/AuthProvider";
import { Button, clasesBoton } from "@/components/ui/Button";
import {
  IconoAlerta,
  IconoArchivo,
  IconoCheckCirculo,
  IconoDestello,
  IconoEmblema,
  IconoFiltros,
  IconoFormas,
  IconoMas,
} from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { useToast } from "@/components/ui/Toast";
import { catalogo as api } from "@/lib/api/panel";
import { formatearPrecio } from "@/lib/formato";
import { tieneCapacidad } from "@/lib/panel/acceso";
import { formatearSolesEnteros, mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";
import type { FiltrosProductos, OrdenProductos, ProductoEnLista } from "@/types/panel";

import { Buscador } from "../Buscador";
import { EncabezadoPagina } from "../EncabezadoPagina";
import { Insignia, type TonoInsignia } from "../EstadoBadge";
import { EstadoError } from "../EstadoError";
import { Interruptor } from "../Interruptor";
import { ModalConfirmacion } from "../ModalConfirmacion";
import { SelectFiltro } from "../SelectFiltro";
import { EstadoVacio, TablaDatos, type ColumnaTabla } from "../TablaDatos";
import { IconoMetrica, TarjetaMetrica } from "../TarjetaMetrica";
import { aplanarCategorias } from "./comun";

const ESTADOS = {
  activos: { etiqueta: "Activos", filtro: { activo: true } },
  inactivos: { etiqueta: "Inactivos", filtro: { activo: false } },
  destacados: { etiqueta: "Destacados", filtro: { destacado: true } },
  sin_stock: { etiqueta: "Sin stock", filtro: { sin_stock: true } },
} satisfies Record<string, { etiqueta: string; filtro: FiltrosProductos }>;
type Estado = keyof typeof ESTADOS;

const ORDENES: Record<OrdenProductos, string> = {
  recientes: "Más recientes",
  antiguos: "Más antiguos",
  nombre: "Nombre (A–Z)",
  "-nombre": "Nombre (Z–A)",
  precio: "Precio menor",
  "-precio": "Precio mayor",
};

const STOCK: Record<ProductoEnLista["estado_stock"], TonoInsignia> = {
  ok: "exito",
  stock_bajo: "aviso",
  agotado: "peligro",
};

function rangoPrecios({ precio_min, precio_max }: ProductoEnLista) {
  if (!precio_min || !precio_max) return "Sin tamaños";
  if (precio_min === precio_max) return formatearPrecio(precio_min);
  return `${formatearPrecio(precio_min)} – ${formatearPrecio(precio_max)}`;
}

function textoMostrando(mostrados: number, total: number) {
  if (mostrados === total) return mostrados === 1 ? "Mostrando 1 producto" : `Mostrando ${mostrados} productos`;
  return `Mostrando ${mostrados} de ${total} productos`;
}

export function PaginaProductos() {
  const parametros = useSearchParams();
  const router = useRouter();
  const ruta = usePathname();
  const toast = useToast();
  const { usuario } = useAuth();
  const puedeEditar = tieneCapacidad(usuario?.capacidades, "catalogo.gestionar");

  const busqueda = parametros.get("q") ?? "";
  const categoria = Number(parametros.get("categoria")) || undefined;
  const estadoUrl = parametros.get("estado") ?? "";
  const estado = estadoUrl in ESTADOS ? (estadoUrl as Estado) : null;
  const ordenUrl = parametros.get("orden") ?? "";
  const orden = ordenUrl in ORDENES ? (ordenUrl as OrdenProductos) : undefined;
  const pagina = Math.max(1, Number(parametros.get("pagina")) || 1);
  const conFiltros = Boolean(busqueda || categoria || estado);

  function navegar(cambios: Record<string, string | null>) {
    const nuevos = new URLSearchParams(parametros);
    for (const [clave, valor] of Object.entries(cambios)) {
      if (valor === null || valor === "") nuevos.delete(clave);
      else nuevos.set(clave, valor);
    }
    router.replace(nuevos.size ? `${ruta}?${nuevos}` : ruta, { scroll: false });
  }

  const filtros: FiltrosProductos = {
    q: busqueda,
    categoria,
    orden,
    pagina,
    ...(estado ? ESTADOS[estado].filtro : {}),
  };
  const lista = useConsulta(JSON.stringify(filtros), (signal) => api.listarProductos(filtros, { signal }));
  const resumen = useConsulta("resumen", (signal) => api.obtenerResumenCatalogo({ signal }));
  const categorias = useConsulta("categorias", (signal) => api.listarCategorias({ signal }));

  // Cambios de "activo" ya guardados, hasta que la lista se recargue.
  const [activos, setActivos] = useState<Record<number, boolean>>({});
  const [porDesactivar, setPorDesactivar] = useState<ProductoEnLista | null>(null);
  const [guardando, setGuardando] = useState<number | null>(null);

  async function cambiarActivo(producto: ProductoEnLista, activo: boolean) {
    setGuardando(producto.id);
    setActivos((actuales) => ({ ...actuales, [producto.id]: activo }));
    try {
      await api.editarProducto(producto.id, { activo });
      setPorDesactivar(null);
      toast.exito(activo ? `«${producto.nombre}» ya se ve en la tienda.` : `«${producto.nombre}» ya no se ve en la tienda.`);
      resumen.recargar();
    } catch (error) {
      setActivos((actuales) => ({ ...actuales, [producto.id]: !activo }));
      toast.error(mensajeDeError(error, "No se pudo cambiar el estado del producto."));
    } finally {
      setGuardando(null);
    }
  }

  const columnas: ColumnaTabla<ProductoEnLista>[] = [
    {
      clave: "miniatura",
      encabezado: "Miniatura",
      celda: (p) => (
        <div className="relative size-16 overflow-hidden rounded-sm bg-crema">
          {p.miniatura_url ? (
            <ImagenCloudinary
              src={p.miniatura_url}
              alt=""
              fill
              sizes="4rem"
              className="object-cover outline -outline-offset-1 outline-black/10"
            />
          ) : (
            <span className="flex size-full items-center justify-center text-dorado">
              <IconoEmblema tamano={24} />
            </span>
          )}
        </div>
      ),
    },
    {
      clave: "nombre",
      encabezado: "Nombre del producto",
      celda: (p) => (
        <div className="min-w-56">
          <Link
            href={`/panel/productos/${p.id}`}
            className="text-lg font-medium text-marino-oscuro underline-offset-4 hover:underline"
          >
            {p.nombre}
          </Link>
          {p.sku && (
            <p className="mt-1 text-xs font-medium tracking-[0.12em] text-tinta uppercase">SKU: {p.sku}</p>
          )}
        </div>
      ),
    },
    {
      clave: "categoria",
      encabezado: "Categoría",
      celda: (p) => (
        <span className="inline-block max-w-40 rounded-md bg-crema px-3 py-1.5 text-sm text-pretty text-tinta">
          {p.categoria_ruta}
        </span>
      ),
    },
    {
      clave: "precios",
      encabezado: "Rango de precios",
      celda: (p) => (
        <span className="font-serif text-xl whitespace-nowrap text-dorado-oscuro tabular-nums">{rangoPrecios(p)}</span>
      ),
    },
    {
      clave: "tamanos",
      encabezado: "Tamaños",
      celda: (p) => (
        <span className="whitespace-nowrap">
          {p.cantidad_tamanos === 1 ? "1 tamaño" : `${p.cantidad_tamanos} tamaños`}
        </span>
      ),
    },
    {
      clave: "stock",
      encabezado: "Stock total",
      celda: (p) => (
        <Insignia tono={STOCK[p.estado_stock]} punto>
          <span className="normal-case">{p.stock_total === 0 ? "Agotado" : `${p.stock_total} uds.`}</span>
        </Insignia>
      ),
    },
    {
      clave: "activo",
      encabezado: "Activo",
      celda: (p) => {
        const activo = activos[p.id] ?? p.activo;
        return (
          <Interruptor
            activo={activo}
            disabled={!puedeEditar || guardando === p.id}
            aria-label={`${p.nombre}: visible en la tienda`}
            alCambiar={(nuevo) => (nuevo ? cambiarActivo(p, true) : setPorDesactivar(p))}
          />
        );
      },
    },
  ];

  const datosResumen = resumen.datos;

  return (
    <div className="flex flex-col gap-8">
      <EncabezadoPagina
        grande
        destello={false}
        etiqueta={
          <>
            Catálogo artesanal <span aria-hidden>✦</span> <span className="text-marino-oscuro">Belenes Joshua</span>
          </>
        }
        titulo="Productos"
        descripcion="Gestiona las piezas, escalas, precios y disponibilidad de tu taller."
        acciones={
          puedeEditar && (
            <Link href="/panel/productos/nuevo" className={clasesBoton()}>
              <IconoMas tamano={18} />
              Nuevo producto
            </Link>
          )
        }
      />

      {datosResumen && (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 2xl:grid-cols-4">
          <TarjetaMetrica
            etiqueta="Total piezas"
            valor={datosResumen.total_productos}
            adorno={<IconoMetrica><IconoArchivo tamano={22} /></IconoMetrica>}
          />
          <TarjetaMetrica
            etiqueta="Activos en tienda"
            valor={datosResumen.activos}
            adorno={<IconoMetrica tono="olivo"><IconoCheckCirculo tamano={22} /></IconoMetrica>}
          />
          <TarjetaMetrica
            etiqueta="Stock bajo"
            valor={datosResumen.con_stock_bajo}
            adorno={<IconoMetrica tono="dorado"><IconoAlerta tamano={22} /></IconoMetrica>}
          />
          <TarjetaMetrica
            destacada
            etiqueta="Valorización"
            valor={formatearSolesEnteros(datosResumen.valorizacion)}
            detalle="Precio por unidades disponibles"
            adorno={
              <span className="inline-flex size-12 items-center justify-center rounded-lg bg-marino-oscuro text-crema">
                <IconoDestello tamano={22} />
              </span>
            }
          />
        </div>
      )}

      <div className="flex flex-wrap gap-4 rounded-lg border border-transparent bg-blanco p-5 shadow-tarjeta">
        <Buscador
          key={busqueda}
          variante="relleno"
          etiqueta="Buscar productos"
          placeholder="Buscar por nombre o SKU (ej. BJ-PRA-01)…"
          valorInicial={busqueda}
          alBuscar={(texto) => navegar({ q: texto, pagina: null })}
          className="w-full sm:w-auto sm:min-w-72 sm:flex-[3]"
        />
        <SelectFiltro
          etiqueta="Categoría"
          icono={<IconoFormas tamano={18} />}
          value={categoria ?? ""}
          onChange={(evento) => navegar({ categoria: evento.target.value, pagina: null })}
          className="w-full sm:w-auto sm:min-w-64 sm:flex-[2]"
        >
          <option value="">Todas</option>
          {aplanarCategorias(categorias.ultimos ?? []).map((opcion) => (
            <option key={opcion.id} value={opcion.id}>
              {opcion.etiqueta}
              {opcion.activa ? "" : " (inactiva)"}
            </option>
          ))}
        </SelectFiltro>
        <SelectFiltro
          etiqueta="Estado"
          icono={<IconoFiltros tamano={18} />}
          value={estado ?? ""}
          onChange={(evento) => navegar({ estado: evento.target.value, pagina: null })}
          className="w-full sm:w-auto sm:min-w-48 sm:flex-1"
        >
          <option value="">Todos</option>
          {Object.entries(ESTADOS).map(([valor, { etiqueta }]) => (
            <option key={valor} value={valor}>
              {etiqueta}
            </option>
          ))}
        </SelectFiltro>
        <SelectFiltro
          etiqueta="Orden"
          value={orden ?? "recientes"}
          onChange={(evento) => navegar({ orden: evento.target.value === "recientes" ? null : evento.target.value, pagina: null })}
          className="w-full sm:w-auto sm:min-w-52 sm:flex-1"
        >
          {Object.entries(ORDENES).map(([valor, etiqueta]) => (
            <option key={valor} value={valor}>
              {etiqueta}
            </option>
          ))}
        </SelectFiltro>
      </div>

      {lista.error ? (
        <EstadoError
          mensaje={mensajeDeError(lista.error, "No se pudieron cargar los productos.")}
          alReintentar={lista.recargar}
        />
      ) : (
        <TablaDatos
          titulo="Productos del catálogo"
          columnas={columnas}
          filas={lista.datos?.results ?? []}
          claveFila={(p) => p.id}
          cargando={!lista.datos}
          pie={lista.datos && <span role="status">{textoMostrando(lista.datos.results.length, lista.datos.count)}</span>}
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
                titulo="No hay productos con estos filtros"
                descripcion={busqueda ? `Nada coincide con «${busqueda}».` : undefined}
                accion={
                  <Button variante="outline" onClick={() => navegar({ q: null, categoria: null, estado: null, pagina: null })}>
                    Quitar filtros
                  </Button>
                }
              />
            ) : (
              <EstadoVacio
                titulo="Aún no hay productos"
                descripcion="Crea el primero con sus tamaños, precios e imágenes."
                accion={
                  puedeEditar && (
                    <Link href="/panel/productos/nuevo" className={clasesBoton()}>
                      Nuevo producto
                    </Link>
                  )
                }
              />
            )
          }
        />
      )}

      <ModalConfirmacion
        abierto={porDesactivar !== null}
        alCerrar={() => setPorDesactivar(null)}
        alConfirmar={() => porDesactivar && cambiarActivo(porDesactivar, false)}
        titulo={`¿Desactivar «${porDesactivar?.nombre ?? ""}»?`}
        descripcion="Dejará de verse en la tienda. Sus pedidos no cambian y puedes volver a activarlo cuando quieras."
        textoConfirmar="Desactivar producto"
        destructiva
        procesando={guardando !== null}
      />
    </div>
  );
}
