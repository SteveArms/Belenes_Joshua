import { CircleCheck, MessageCircle } from "lucide-react";
import Link from "next/link";

import { enlaceTelefono, enlaceWhatsapp } from "@/components/contacto/enlaces";
import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { IconoFlecha } from "@/components/ui/Iconos";
import type { PaginaNosotros } from "@/types/contenido";
import type { ConfiguracionTienda } from "@/types/facturacion";

interface PropsLlamadaAccion {
  pagina: PaginaNosotros;
  configuracion: ConfiguracionTienda | null;
}

export function LlamadaAccion({ pagina, configuracion }: PropsLlamadaAccion) {
  if (!pagina.titulo_llamada_accion) return null;
  const whatsapp = configuracion ? enlaceWhatsapp(configuracion.numero_whatsapp) : null;
  const telefono = configuracion?.telefono_contacto;
  const claseSecundario = clasesBoton({ variante: "outline-inverso", tamano: "lg" });

  return (
    <section aria-labelledby="llamada-titulo" className="bg-olivo-oscuro py-12 sm:py-16">
      <Container>
        <div className="grid grid-cols-1 gap-10 rounded-lg bg-marino-oscuro p-6 shadow-flotante sm:p-10 lg:grid-cols-[minmax(0,1fr)_auto] lg:items-center lg:gap-16 lg:p-14">
          <div>
            {pagina.antetitulo_llamada_accion ? (
              <p className="inline-block rounded-sm bg-marino px-3 py-1.5 text-xs font-semibold tracking-wider text-dorado-suave uppercase">
                {pagina.antetitulo_llamada_accion}
              </p>
            ) : null}
            <h2
              id="llamada-titulo"
              className="mt-5 max-w-xl font-serif text-3xl leading-tight font-bold tracking-[-0.01em] text-balance text-blanco sm:text-4xl"
            >
              {pagina.titulo_llamada_accion}
            </h2>
            {pagina.texto_llamada_accion ? (
              <p className="mt-4 max-w-2xl leading-relaxed text-pretty text-bruma">
                {pagina.texto_llamada_accion}
              </p>
            ) : null}
            {pagina.puntos_llamada_accion.length > 0 ? (
              <ul className="mt-6 flex flex-wrap gap-x-8 gap-y-3 text-sm text-crema">
                {pagina.puntos_llamada_accion.map((punto) => (
                  <li key={punto} className="flex items-center gap-2">
                    <CircleCheck aria-hidden size={18} strokeWidth={1.75} className="shrink-0 text-dorado-suave" />
                    {punto}
                  </li>
                ))}
              </ul>
            ) : null}
          </div>

          <div className="flex flex-col gap-3">
            <Link href="/catalogo" className={clasesBoton({ variante: "secundario", tamano: "lg" })}>
              Ver catálogo
              <IconoFlecha tamano={18} className="rtl:-scale-x-100" />
            </Link>
            {whatsapp ? (
              <a href={whatsapp} target="_blank" rel="noopener noreferrer" className={claseSecundario}>
                <MessageCircle aria-hidden size={18} strokeWidth={2} />
                Escribir por WhatsApp
                <span className="sr-only"> (se abre en otra pestaña)</span>
              </a>
            ) : (
              <Link href="/contacto" className={claseSecundario}>
                Contactar con el taller
              </Link>
            )}
            {telefono ? (
              <p className="mt-3 text-sm text-bruma lg:text-end">
                <span className="block text-xs font-semibold tracking-wider text-dorado-suave uppercase">
                  Teléfono del taller
                </span>
                <a
                  href={enlaceTelefono(telefono)}
                  className="inline-flex min-h-10 items-center font-serif text-lg font-bold text-blanco tabular-nums underline-offset-4 hover:underline"
                >
                  <bdi>{telefono}</bdi>
                </a>
              </p>
            ) : null}
          </div>
        </div>
      </Container>
    </section>
  );
}
