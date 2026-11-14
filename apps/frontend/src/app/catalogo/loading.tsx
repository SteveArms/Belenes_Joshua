import { EsqueletoProductos } from "@/components/catalogo/EsqueletoProductos";
import { Container } from "@/components/ui/Container";

const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

export default function CargandoCatalogo() {
  return (
    <div role="status" aria-label="Cargando el catálogo">
      <section className="luz-vela pt-6 pb-10 sm:pt-8">
        <Container>
          <div className={`h-3 w-40 ${tono}`} />
          <div className={`mt-8 h-3 w-48 ${tono}`} />
          <div className={`mt-5 h-12 w-full max-w-2xl ${tono}`} />
          <div className={`mt-5 h-4 w-full max-w-xl ${tono}`} />
        </Container>
      </section>
      <Container className="pb-20">
        <div className="lg:grid lg:grid-cols-[17rem_minmax(0,1fr)] lg:gap-8 xl:gap-10">
          <div className={`hidden h-[32rem] lg:block ${tono}`} />
          <div>
            <div className={`h-10 w-full ${tono}`} />
            <EsqueletoProductos />
          </div>
        </div>
      </Container>
    </div>
  );
}
