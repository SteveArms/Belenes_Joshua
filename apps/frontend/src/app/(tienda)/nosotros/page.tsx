import type { Metadata } from "next";

import { EstadoSinDatos } from "@/components/inicio/EstadoSinDatos";
import { Equipo } from "@/components/nosotros/Equipo";
import { FranjaCifras } from "@/components/nosotros/FranjaCifras";
import { Historia } from "@/components/nosotros/Historia";
import { LlamadaAccion } from "@/components/nosotros/LlamadaAccion";
import { PortadaNosotros } from "@/components/nosotros/PortadaNosotros";
import { ProcesoArtesanal } from "@/components/nosotros/ProcesoArtesanal";
import { Valores } from "@/components/nosotros/Valores";
import { Container } from "@/components/ui/Container";
import { obtenerPaginaNosotros } from "@/lib/api/contenido";
import { obtenerConfiguracionTienda } from "@/lib/api/tienda";
import { urlImagenParaCompartir } from "@/lib/cloudinary";
import { resumir } from "@/lib/texto";

export async function generateMetadata(): Promise<Metadata> {
  const resultado = await obtenerPaginaNosotros();
  if (!resultado.ok) return { title: "Nosotros", alternates: { canonical: "/nosotros" } };

  const { pagina } = resultado.datos;
  const descripcion = resumir(pagina.texto_historia || pagina.subtitulo || pagina.titulo);
  const imagen = pagina.imagen_portada;
  return {
    title: "Nosotros",
    description: descripcion,
    alternates: { canonical: "/nosotros" },
    openGraph: {
      type: "website",
      title: "Nosotros | Belenes Joshua",
      description: descripcion,
      url: "/nosotros",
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

export default async function PaginaNosotros() {
  const [resultado, resultadoTienda] = await Promise.all([
    obtenerPaginaNosotros(),
    obtenerConfiguracionTienda(),
  ]);

  if (!resultado.ok) {
    return (
      <Container className="py-16 text-center sm:py-20">
        <h1 className="font-serif text-4xl font-bold text-marino-oscuro">Nosotros</h1>
        <EstadoSinDatos mensaje="No pudimos cargar esta página. Vuelve a intentarlo en unos minutos; mientras tanto, puedes ver nuestros pesebres en el catálogo." />
      </Container>
    );
  }

  const { pagina, valores, pasos, materiales, cifras, equipo } = resultado.datos;
  return (
    <>
      <PortadaNosotros pagina={pagina} />
      <Historia pagina={pagina} datos={cifras.historia} materiales={materiales} />
      <ProcesoArtesanal pagina={pagina} pasos={pasos} />
      <FranjaCifras cifras={cifras.franja} />
      <Valores pagina={pagina} valores={valores} />
      <Equipo pagina={pagina} equipo={equipo} cifras={cifras.fundador} />
      <LlamadaAccion
        pagina={pagina}
        configuracion={resultadoTienda.ok ? resultadoTienda.datos : null}
      />
    </>
  );
}
