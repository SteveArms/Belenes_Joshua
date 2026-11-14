import { ChevronRight } from "lucide-react";
import Link from "next/link";

import { TarjetaProducto } from "@/components/catalogo/TarjetaProducto";
import { Carrusel } from "@/components/ui/Carrusel";
import { Container } from "@/components/ui/Container";
import { obtenerProductosDestacados } from "@/lib/api/catalogo";
import type { ProductoResumen } from "@/types/catalogo";

import { EncabezadoSeccion } from "./EncabezadoSeccion";
import { EstadoSinDatos } from "./EstadoSinDatos";

const ANTETITULO = "Estructuras arquitectónicas navideñas";
const TITULO = "Pesebres Navideños Más Apreciados";
const DESCRIPCION = (
  <>
    Estructuras y casitas para misterios en diferentes escalas y precios.{" "}
    <em>(No incluye figuras).</em>
  </>
);
const ENLACE_TODOS = "Ver todos los modelos de pesebres";

async function cargarProductos(): Promise<ProductoResumen[] | null> {
  try {
    return await obtenerProductosDestacados();
  } catch {
    return null;
  }
}

export async function ProductosDestacados() {
  const productos = await cargarProductos();

  return (
    <section aria-labelledby="destacados-titulo" className="pt-10 pb-14 sm:pt-12 sm:pb-16">
      <Container>
        <EncabezadoSeccion
          id="destacados-titulo"
          antetitulo={ANTETITULO}
          titulo={TITULO}
          descripcion={DESCRIPCION}
          alineacion="inicio"
        />

        {productos && productos.length > 0 ? (
          <div className="mt-8">
            <Carrusel
              etiqueta="Pesebres destacados"
              acciones={
                <Link
                  href="/catalogo"
                  className="inline-flex min-h-10 items-center gap-1 text-xs font-semibold tracking-wider text-marino-oscuro uppercase underline-offset-4 hover:underline"
                >
                  {ENLACE_TODOS}
                  <ChevronRight aria-hidden size={16} className="rtl:-scale-x-100" />
                </Link>
              }
            >
              {productos.map((producto) => (
                <TarjetaProducto key={producto.id} producto={producto} />
              ))}
            </Carrusel>
          </div>
        ) : (
          <EstadoSinDatos
            mensaje={
              productos
                ? "Pronto mostraremos aquí nuestros pesebres más apreciados. Mientras tanto, recorre el catálogo completo."
                : "No pudimos cargar los pesebres destacados. Recarga la página en unos minutos o recorre el catálogo completo."
            }
          />
        )}
      </Container>
    </section>
  );
}
