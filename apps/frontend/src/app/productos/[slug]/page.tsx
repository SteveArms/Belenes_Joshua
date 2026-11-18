import { Sparkle } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { TarjetaProducto } from "@/components/catalogo/TarjetaProducto";
import { EncabezadoSeccion } from "@/components/inicio/EncabezadoSeccion";
import { CompraProducto, ControlesCompra } from "@/components/producto/CompraProducto";
import { Disponibilidad, DisponibilidadElegida } from "@/components/producto/Disponibilidad";
import { CaracteristicasPieza, FichaElegida, FichaProducto } from "@/components/producto/FichaProducto";
import { GaleriaProducto } from "@/components/producto/GaleriaProducto";
import { PanelPrecio, SelectorTamano } from "@/components/producto/SelectorTamano";
import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { IconoEscudo } from "@/components/ui/Iconos";
import { obtenerProducto, obtenerRelacionados } from "@/lib/api/catalogo";
import { obtenerMapaDisponibilidad, obtenerProductosAgotados } from "@/lib/api/inventario";
import { urlCatalogo } from "@/lib/catalogo/filtros";
import { elegirVariante } from "@/lib/catalogo/variantes";
import { urlImagenParaCompartir } from "@/lib/cloudinary";

interface PropsPagina {
  params: Promise<{ slug: string }>;
}

function resumir(texto: string, maximo = 160) {
  const limpio = texto.replace(/\s+/g, " ").trim();
  return limpio.length <= maximo ? limpio : `${limpio.slice(0, maximo - 1).trimEnd()}…`;
}

export async function generateMetadata({ params }: PropsPagina): Promise<Metadata> {
  const { slug } = await params;
  const resultado = await obtenerProducto(slug);
  if (!resultado.ok) {
    if (resultado.estadoHttp === 404) notFound();
    return { title: "Producto no disponible" };
  }

  const producto = resultado.datos;
  const descripcion = resumir(producto.descripcion_corta || producto.descripcion || producto.nombre);
  const imagen = producto.imagen_principal;
  return {
    title: producto.nombre,
    description: descripcion,
    alternates: { canonical: `/productos/${producto.slug}` },
    openGraph: {
      type: "website",
      title: producto.nombre,
      description: descripcion,
      url: `/productos/${producto.slug}`,
      images: imagen
        ? [
            {
              url: urlImagenParaCompartir(imagen.url),
              width: 1200,
              height: 630,
              alt: imagen.texto_alternativo,
            },
          ]
        : undefined,
    },
  };
}

export default async function PaginaProducto({ params }: PropsPagina) {
  const { slug } = await params;
  const resultado = await obtenerProducto(slug);

  if (!resultado.ok) {
    if (resultado.estadoHttp === 404) notFound();
    return <ErrorProducto />;
  }

  const producto = resultado.datos;
  const { categoria, variantes } = producto;
  const disponibilidad = await obtenerMapaDisponibilidad(variantes.map((variante) => variante.id));
  // Mientras se lee ?tamano= en el cliente se muestra la variante por defecto.
  const inicial = elegirVariante(variantes, null, disponibilidad);
  const disponibilidadInicial = disponibilidad?.[inicial.id] ?? null;

  return (
    <>
      <Container className="pt-6 pb-16 sm:pt-8 lg:pb-20">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <nav aria-label="Ruta de navegación">
            <ol className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-tinta">
              <li>
                <Link href="/" className="underline-offset-4 hover:underline">
                  Inicio
                </Link>
              </li>
              <Separador />
              <li>
                <Link href="/catalogo" className="underline-offset-4 hover:underline">
                  Catálogo
                </Link>
              </li>
              {categoria.padre ? (
                <>
                  <Separador />
                  <li>
                    <Link
                      href={urlCatalogo({ categoria: categoria.padre.slug })}
                      className="underline-offset-4 hover:underline"
                    >
                      {categoria.padre.nombre}
                    </Link>
                  </li>
                </>
              ) : null}
              <Separador />
              <li>
                <Link
                  href={urlCatalogo({ categoria: categoria.slug })}
                  className="underline-offset-4 hover:underline"
                >
                  {categoria.nombre}
                </Link>
              </li>
              <Separador />
              <li aria-current="page" className="font-medium text-marino-oscuro">
                {producto.nombre}
              </li>
            </ol>
          </nav>
          <p className="hidden items-center gap-2 rounded-full bg-linea/60 px-3 py-1.5 text-xs font-semibold tracking-wider text-marino-oscuro uppercase md:inline-flex">
            <IconoEscudo tamano={14} className="text-dorado-oscuro" />
            Taller artesanal en Arequipa
          </p>
        </div>

        <div className="mt-6 grid gap-8 lg:grid-cols-[auto_minmax(0,1fr)] lg:gap-12">
          <GaleriaProducto imagenes={producto.imagenes} />

          <div>
            <p className="text-xs font-semibold tracking-[0.15em] text-dorado-oscuro uppercase">
              {categoria.nombre}
            </p>
            <h1 className="mt-3 font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro sm:text-4xl">
              {producto.nombre}
            </h1>

            <Card relleno={false} className="mt-6 overflow-hidden">
              <Suspense
                fallback={
                  <PanelPrecio
                    variantes={variantes}
                    seleccionada={inicial}
                    disponibilidad={disponibilidad}
                  />
                }
              >
                <SelectorTamano variantes={variantes} disponibilidad={disponibilidad} />
              </Suspense>
              <Suspense fallback={<Disponibilidad estado={disponibilidadInicial?.estado ?? null} />}>
                <DisponibilidadElegida variantes={variantes} disponibilidad={disponibilidad} />
              </Suspense>
            </Card>

            {producto.descripcion ? (
              <section aria-labelledby="descripcion-titulo" className="mt-8">
                <h2
                  id="descripcion-titulo"
                  className="font-serif text-xl font-bold text-marino-oscuro"
                >
                  Descripción
                </h2>
                <p className="mt-3 leading-relaxed text-pretty whitespace-pre-line text-tinta">
                  {producto.descripcion}
                </p>
              </section>
            ) : null}

            <div className="mt-8">
              <Suspense
                fallback={
                  <ControlesCompra
                    nombre={producto.nombre}
                    varianteId={inicial.id}
                    disponibilidad={disponibilidadInicial}
                  />
                }
              >
                <CompraProducto
                  nombre={producto.nombre}
                  variantes={variantes}
                  disponibilidad={disponibilidad}
                />
              </Suspense>
            </div>

            <div className="mt-4">
              <Suspense
                fallback={
                  <FichaProducto
                    variantes={variantes}
                    variante={inicial}
                    categoria={categoria.nombre}
                  />
                }
              >
                <FichaElegida
                  variantes={variantes}
                  disponibilidad={disponibilidad}
                  categoria={categoria.nombre}
                />
              </Suspense>
            </div>

            <div className="mt-6">
              <CaracteristicasPieza />
            </div>
          </div>
        </div>
      </Container>

      <Suspense fallback={null}>
        <Relacionados slug={producto.slug} />
      </Suspense>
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

async function Relacionados({ slug }: { slug: string }) {
  const resultado = await obtenerRelacionados(slug);
  if (!resultado.ok || resultado.datos.length === 0) return null;
  const agotados = await obtenerProductosAgotados(resultado.datos.map((producto) => producto.id));

  return (
    <section aria-labelledby="relacionados-titulo" className="border-t border-linea bg-blanco/50 py-14 sm:py-16">
      <Container>
        <EncabezadoSeccion
          id="relacionados-titulo"
          antetitulo="De la misma colección"
          titulo="Productos relacionados"
          alineacion="inicio"
        />
        <ul className="mt-8 grid grid-cols-2 gap-4 sm:gap-6 lg:grid-cols-4">
          {resultado.datos.map((producto) => (
            <li key={producto.id}>
              <TarjetaProducto
                producto={producto}
                agotado={agotados.has(producto.id)}
                sizes="(min-width: 1024px) 22vw, 50vw"
              />
            </li>
          ))}
        </ul>
      </Container>
    </section>
  );
}

function ErrorProducto() {
  return (
    <Container className="py-20">
      <Card className="mx-auto flex max-w-xl flex-col items-center px-6 py-14 text-center">
        <h1 className="font-serif text-2xl font-bold text-balance text-marino-oscuro">
          No pudimos cargar este producto
        </h1>
        <p className="mt-2 max-w-md text-sm text-pretty text-tinta">
          Revisa tu conexión y vuelve a intentarlo en unos minutos.
        </p>
        <Link href="/catalogo" className={clasesBoton({ className: "mt-6" })}>
          Volver al catálogo
        </Link>
      </Card>
    </Container>
  );
}
