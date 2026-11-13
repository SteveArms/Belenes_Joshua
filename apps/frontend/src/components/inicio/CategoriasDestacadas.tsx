import { TarjetaCategoria } from "@/components/catalogo/TarjetaCategoria";
import { Container } from "@/components/ui/Container";
import { obtenerCategoriasDestacadas } from "@/lib/api/catalogo";
import type { Categoria } from "@/types/catalogo";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

const ANTETITULO = "Complementos para tu nacimiento";
const TITULO = "Todo para tu Escenario Navideño";
const DESCRIPCION =
  "Encuentra por categoría lo que necesitas para ambientar tu nacimiento y tu hogar en Navidad.";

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
    <section aria-labelledby="categorias-titulo" className="bg-blanco/50 py-16 sm:py-20">
      <Container>
        <EncabezadoSeccion
          id="categorias-titulo"
          antetitulo={ANTETITULO}
          titulo={TITULO}
          descripcion={DESCRIPCION}
        />
        <ul className="mt-12 grid gap-6 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5">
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
