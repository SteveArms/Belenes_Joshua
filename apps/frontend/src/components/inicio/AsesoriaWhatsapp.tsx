import { MessageCircle, Sparkle } from "lucide-react";
import Link from "next/link";

import { clasesBoton } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";

const ANTETITULO = "Asesoría directa por WhatsApp desde Arequipa";
const TITULO = "¿Qué tamaño de pesebre necesita tu misterio navideño?";
const DESCRIPCION =
  "Escríbenos la altura en centímetros de tu San José o Virgen María y te enviaremos fotos de las casitas con la proporción exacta para coordinar el despacho seguro a tu ciudad.";
const BOTON_WHATSAPP = "Consultar medida por WhatsApp";
const BOTON_CATALOGO = "Ver catálogo completo";
const MENSAJE_WHATSAPP = "Hola, quisiera consultar qué tamaño de pesebre necesito para mi misterio.";

// Número en formato internacional sin "+" ni espacios (p. ej. 51987654321).
const NUMERO_WHATSAPP = process.env.NEXT_PUBLIC_WHATSAPP_NUMERO;

const enlaceWhatsapp = NUMERO_WHATSAPP
  ? `https://wa.me/${NUMERO_WHATSAPP}?text=${encodeURIComponent(MENSAJE_WHATSAPP)}`
  : "/contacto";

export function AsesoriaWhatsapp() {
  return (
    <section aria-labelledby="asesoria-titulo" className="bg-blanco/50 pt-8 pb-16 sm:pb-20">
      <Container>
        <div className="flex flex-col gap-8 rounded-2xl bg-linear-to-br from-marino to-marino-oscuro p-8 shadow-tarjeta sm:p-10 lg:flex-row lg:items-center lg:justify-between lg:gap-12 lg:p-12">
          <div className="max-w-2xl">
            <p className="flex items-center gap-2 text-xs font-semibold tracking-[0.2em] text-dorado-suave uppercase">
              <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} className="shrink-0" />
              {ANTETITULO}
            </p>
            <h2
              id="asesoria-titulo"
              className="mt-3 font-serif text-2xl leading-tight font-bold text-balance text-blanco sm:text-3xl"
            >
              {TITULO}
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-pretty text-bruma sm:text-base">
              {DESCRIPCION}
            </p>
          </div>

          <div className="flex shrink-0 flex-col gap-3 sm:flex-row">
            <a
              href={enlaceWhatsapp}
              {...(NUMERO_WHATSAPP ? { target: "_blank", rel: "noopener noreferrer" } : {})}
              className={clasesBoton({ variante: "secundario" })}
            >
              <MessageCircle aria-hidden size={18} strokeWidth={1.75} />
              {BOTON_WHATSAPP}
              {NUMERO_WHATSAPP ? <span className="sr-only"> (se abre en otra pestaña)</span> : null}
            </a>
            <Link
              href="/catalogo"
              className={clasesBoton({ variante: "outline-inverso" })}
            >
              {BOTON_CATALOGO}
            </Link>
          </div>
        </div>
      </Container>
    </section>
  );
}
