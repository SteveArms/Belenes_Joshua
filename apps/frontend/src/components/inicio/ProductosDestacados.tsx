import { TarjetaProducto } from "@/components/catalogo/TarjetaProducto";
import { Carrusel } from "@/components/ui/Carrusel";
import { Container } from "@/components/ui/Container";
import { obtenerProductosDestacados } from "@/lib/api/catalogo";
import { obtenerProductosAgotados } from "@/lib/api/inventario";

import { EncabezadoSeccion } from "./EncabezadoSeccion";
import { EnlaceSeccion } from "./EnlaceSeccion";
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

export async function ProductosDestacados() {
  const resultado = await obtenerProductosDestacados();
  const productos = resultado.ok ? resultado.datos : null;
  const agotados = await obtenerProductosAgotados(productos?.map((producto) => producto.id) ?? []);

  const encabezado = (
    <div>
      <EncabezadoSeccion
        id="destacados-titulo"
        antetitulo={ANTETITULO}
        titulo={TITULO}
        descripcion={DESCRIPCION}
        alineacion="inicio"
      />
      <div className="mt-4">
        <EnlaceSeccion href={{ pathname: "/catalogo", query: { categoria: "pesebres" } }}>
          {ENLACE_TODOS}
        </EnlaceSeccion>
      </div>
    </div>
  );

  return (
    <section aria-labelledby="destacados-titulo" className="pt-10 pb-14 sm:pt-12 sm:pb-16">
      <Container>
        {productos && productos.length > 0 ? (
          <Carrusel etiqueta="Pesebres destacados" acciones={encabezado}>
            {productos.map((producto) => (
              <TarjetaProducto
                key={producto.id}
                producto={producto}
                agotado={agotados.has(producto.id)}
              />
            ))}
          </Carrusel>
        ) : (
          <>
            {encabezado}
            <EstadoSinDatos
              mensaje={
                productos
                  ? "Pronto mostraremos aquí nuestros pesebres más apreciados. Mientras tanto, recorre el catálogo completo."
                  : "No pudimos cargar los pesebres destacados. Recarga la página en unos minutos o recorre el catálogo completo."
              }
            />
          </>
        )}
      </Container>
    </section>
  );
}
