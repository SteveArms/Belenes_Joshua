import { Sparkle } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { Suspense, type ReactNode } from "react";

import {
  BotonFiltrosMovil,
  BuscadorCatalogo,
  SelectorOrden,
} from "@/components/catalogo/ControlesCatalogo";
import { EsqueletoProductos } from "@/components/catalogo/EsqueletoProductos";
import { FiltrosCatalogo } from "@/components/catalogo/FiltrosCatalogo";
import { Paginacion } from "@/components/catalogo/Paginacion";
import { TarjetaProducto } from "@/components/catalogo/TarjetaProducto";
import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { listarProductos, obtenerArbolCategorias, obtenerTamanos } from "@/lib/api/catalogo";
import { obtenerProductosAgotados } from "@/lib/api/inventario";
import { buscarCategoria, leerFiltros, urlCatalogo } from "@/lib/catalogo/filtros";
import type { FiltrosProductos } from "@/types/catalogo";

const TITULO = "Catálogo de Pesebres y Decoración Navideña";
const DESCRIPCION =
  "Pesebres, árboles, luces y adornos hechos a mano en Arequipa para tu nacimiento y tu hogar.";
const POR_PAGINA = 12;

interface PropsPagina {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}

async function leerContexto(searchParams: PropsPagina["searchParams"]) {
  const filtros = leerFiltros(await searchParams);
  const [arbol, listaTamanos] = await Promise.all([obtenerArbolCategorias(), obtenerTamanos()]);
  const categorias = arbol.ok ? arbol.datos : [];
  const tamanos = listaTamanos.ok ? listaTamanos.datos : [];
  const { categoria, padre } = buscarCategoria(categorias, filtros.categoria) ?? {};
  return { filtros, categorias, tamanos, categoria, padre };
}

export async function generateMetadata({ searchParams }: PropsPagina): Promise<Metadata> {
  const { categoria } = await leerContexto(searchParams);
  return {
    title: categoria ? `${categoria.nombre} · Catálogo` : "Catálogo",
    description: categoria?.descripcion || DESCRIPCION,
    alternates: {
      canonical: categoria ? `/catalogo?categoria=${categoria.slug}` : "/catalogo",
    },
  };
}

export default async function PaginaCatalogo({ searchParams }: PropsPagina) {
  const { filtros, categorias, tamanos, categoria, padre } = await leerContexto(searchParams);
  const clave = urlCatalogo(filtros);

  return (
    <>
      <section className="luz-vela pt-6 pb-10 sm:pt-8">
        <Container>
          <nav aria-label="Ruta de navegación">
            <ol className="flex flex-wrap items-center gap-2 text-xs font-semibold tracking-wider uppercase">
              <li>
                <Link href="/" className="text-marino underline-offset-4 hover:underline">
                  Inicio
                </Link>
              </li>
              <Separador />
              <li>
                {categoria ? (
                  <Link href="/catalogo" className="text-marino underline-offset-4 hover:underline">
                    Catálogo
                  </Link>
                ) : (
                  <span aria-current="page" className="text-marino-oscuro">
                    Catálogo
                  </span>
                )}
              </li>
              {padre ? (
                <>
                  <Separador />
                  <li>
                    <Link
                      href={urlCatalogo({ categoria: padre.slug })}
                      className="text-marino underline-offset-4 hover:underline"
                    >
                      {padre.nombre}
                    </Link>
                  </li>
                </>
              ) : null}
              {categoria ? (
                <>
                  <Separador />
                  <li aria-current="page" className="text-marino-oscuro">
                    {categoria.nombre}
                  </li>
                </>
              ) : null}
            </ol>
          </nav>

          <p className="mt-8 flex items-center gap-3 text-xs font-semibold tracking-[0.2em] text-dorado-oscuro uppercase">
            <span aria-hidden className="h-px w-8 bg-dorado" />
            Hecho a mano en Arequipa
          </p>
          <h1 className="mt-4 max-w-3xl font-serif text-4xl leading-[1.05] font-bold tracking-[-0.01em] text-balance text-marino-oscuro sm:text-5xl lg:text-6xl">
            {categoria?.nombre ?? TITULO}
          </h1>
          <p className="mt-5 max-w-2xl leading-relaxed text-pretty text-tinta">
            {categoria?.descripcion || DESCRIPCION}
          </p>
        </Container>
      </section>

      <Container className="pb-20">
        <div className="lg:grid lg:grid-cols-[17rem_minmax(0,1fr)] lg:items-start lg:gap-8 xl:gap-10">
          <aside className="hidden lg:block">
            <FiltrosCatalogo key={clave} categorias={categorias} tamanos={tamanos} />
          </aside>

          <section aria-labelledby="resultados-titulo">
            <h2 id="resultados-titulo" className="sr-only">
              Productos
            </h2>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p role="status" className="text-sm text-tinta">
                <Suspense key={clave} fallback={<span className="text-tinta">Buscando productos…</span>}>
                  <ConteoResultados filtros={filtros} />
                </Suspense>
              </p>
              <div className="flex w-full flex-wrap items-center gap-3 sm:w-auto">
                <BuscadorCatalogo key={`buscador-${clave}`} />
                <BotonFiltrosMovil key={clave} categorias={categorias} tamanos={tamanos} />
                <SelectorOrden />
              </div>
            </div>

            <Suspense key={clave} fallback={<EsqueletoProductos />}>
              <ResultadosCatalogo filtros={filtros} />
            </Suspense>
          </section>
        </div>
      </Container>
    </>
  );
}

function Separador() {
  return (
    <li aria-hidden className="text-dorado">
      <Sparkle size={10} fill="currentColor" strokeWidth={0} />
    </li>
  );
}

async function ConteoResultados({ filtros }: { filtros: FiltrosProductos }) {
  const resultado = await listarProductos(filtros);
  if (!resultado.ok) return null;
  const { count } = resultado.datos;
  return (
    <>
      Mostrando{" "}
      <strong className="font-semibold text-marino-oscuro tabular-nums">
        {count} {count === 1 ? "producto" : "productos"}
      </strong>
    </>
  );
}

async function ResultadosCatalogo({ filtros }: { filtros: FiltrosProductos }) {
  const resultado = await listarProductos(filtros);

  if (!resultado.ok) {
    if (resultado.error === "pagina_invalida") {
      return (
        <Aviso
          titulo="Esta página ya no existe"
          texto="Puede que haya menos productos que antes. Vuelve a la primera página."
          accion={
            <Link href={urlCatalogo({ ...filtros, pagina: undefined })} className={clasesBoton()}>
              Ir a la primera página
            </Link>
          }
        />
      );
    }
    return (
      <Aviso
        titulo="No pudimos cargar el catálogo"
        texto="Revisa tu conexión y vuelve a intentarlo en unos minutos."
        accion={
          <a href={urlCatalogo(filtros)} className={clasesBoton()}>
            Reintentar
          </a>
        }
      />
    );
  }

  const { results, count, pagina, total_paginas } = resultado.datos;
  const agotados = await obtenerProductosAgotados(results.map((producto) => producto.id));
  if (count === 0) {
    return (
      <Aviso
        titulo="No encontramos productos con estos filtros"
        texto="Prueba con otra categoría u otro tamaño, amplía el rango de precio o quita la búsqueda."
        accion={
          <Link href="/catalogo" className={clasesBoton({ variante: "outline" })}>
            Limpiar filtros
          </Link>
        }
      />
    );
  }

  return (
    <>
      <ul className="mt-6 grid grid-cols-2 gap-4 sm:gap-6 xl:grid-cols-3">
        {results.map((producto, indice) => (
          <li key={producto.id}>
            <TarjetaProducto
              producto={producto}
              cargaPrioritaria={indice < 3}
              tamano={filtros.tamano}
              agotado={agotados.has(producto.id)}
              sizes="(min-width: 1280px) 22vw, (min-width: 1024px) 33vw, 50vw"
            />
          </li>
        ))}
      </ul>
      <Paginacion
        pagina={pagina}
        totalPaginas={total_paginas}
        total={count}
        porPagina={POR_PAGINA}
        hrefPagina={(numero) => urlCatalogo({ ...filtros, pagina: numero })}
      />
    </>
  );
}

function Aviso({ titulo, texto, accion }: { titulo: string; texto: string; accion: ReactNode }) {
  return (
    <Card className="mt-6 flex flex-col items-center px-6 py-14 text-center">
      <p className="font-serif text-xl font-bold text-balance text-marino-oscuro">{titulo}</p>
      <p className="mt-2 max-w-md text-sm text-pretty text-tinta">{texto}</p>
      <div className="mt-6">{accion}</div>
    </Card>
  );
}
