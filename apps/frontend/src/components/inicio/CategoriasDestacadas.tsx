import { TarjetaCategoria } from "@/components/catalogo/TarjetaCategoria";
import { Container } from "@/components/ui/Container";
import { obtenerCategoriasDestacadas } from "@/lib/api/catalogo";
import type { Categoria } from "@/types/catalogo";

import { EncabezadoSeccion } from "./EncabezadoSeccion";
import { EnlaceSeccion } from "./EnlaceSeccion";

const ANTETITULO = "Complementos para tu nacimiento";
const TITULO = "Todo para tu Escenario Navideño";
const DESCRIPCION =
  "Encuentra por categoría lo que necesitas para ambientar tu nacimiento y tu hogar en Navidad.";
const ENLACE_CATALOGO = "Explorar el catálogo completo";

async function cargarCategorias(): Promise<Categoria[]> {
  try {
    return await obtenerCategoriasDestacadas();
  } catch {
    return [];
  }
}

export async function CategoriasDestacadas() {
  const categorias = await cargarCategorias();
  // Sin categorías la sección no aporta nada: el catálogo sigue accesible desde el menú.
  if (categorias.length === 0) return null;

  return (
    // Franja blanca con bordes: separa con claridad los productos del resto del Inicio.
    <section
      aria-labelledby="categorias-titulo"
      className="border-y border-linea bg-blanco py-14 sm:py-16"
    >
      <Container>
        <EncabezadoSeccion
          id="categorias-titulo"
          antetitulo={ANTETITULO}
          titulo={TITULO}
          descripcion={DESCRIPCION}
          alineacion="inicio"
        />
        <div className="mt-4">
          <EnlaceSeccion href="/catalogo">{ENLACE_CATALOGO}</EnlaceSeccion>
        </div>
        <ul className="mt-6 grid grid-cols-2 gap-4 sm:gap-6 md:grid-cols-3 lg:grid-cols-5">
          {categorias.map((categoria) => (
            <li key={categoria.id}>
              <TarjetaCategoria categoria={categoria} />
            </li>
          ))}
        </ul>
      </Container>
    </section>
  );
}
