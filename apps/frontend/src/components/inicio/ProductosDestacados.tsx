import { ChevronRight } from "lucide-react";
import Link from "next/link";

import { TarjetaProducto } from "@/components/catalogo/TarjetaProducto";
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
    <section aria-labelledby="destacados-titulo" className="py-16 sm:py-20">
      <Container>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <EncabezadoSeccion
            id="destacados-titulo"
            antetitulo={ANTETITULO}
            titulo={TITULO}
            descripcion={DESCRIPCION}
            alineacion="inicio"
          />
          <Link
            href="/catalogo"
            className="inline-flex min-h-10 shrink-0 items-center gap-1 text-xs font-semibold tracking-wider text-marino-oscuro uppercase underline-offset-4 hover:underline"
          >
            {ENLACE_TODOS}
            <ChevronRight aria-hidden size={16} className="rtl:-scale-x-100" />
          </Link>
        </div>

        {productos && productos.length > 0 ? (
          <ul className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {productos.map((producto) => (
              <li key={producto.id}>
                <TarjetaProducto producto={producto} />
              </li>
            ))}
          </ul>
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
