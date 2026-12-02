import { ChevronDown, Sparkle } from "lucide-react";

import { Container } from "@/components/ui/Container";
import { formatearPrecio } from "@/lib/formato";
import type { ConfiguracionTienda } from "@/types/facturacion";

interface Pregunta {
  pregunta: string;
  respuesta: string;
}

// Las respuestas con costos y plazos salen de la configuración de la tienda.
function armarPreguntas(configuracion: ConfiguracionTienda | null): Pregunta[] {
  const preguntas: Pregunta[] = [];
  if (configuracion) {
    const local = configuracion.direccion_local ? ` en ${configuracion.direccion_local}` : "";
    preguntas.push(
      {
        pregunta: "¿Hacen envíos a domicilio?",
        respuesta: `Sí. El envío a domicilio cuesta ${formatearPrecio(configuracion.costo_envio_domicilio)}. Si prefieres, recoge tu pedido sin costo en nuestro local${local}.`,
      },
      {
        pregunta: "¿Cuánto tiempo reservan mi pedido?",
        respuesta: `Reservamos tus productos por ${configuracion.horas_reserva} horas desde que haces el pedido, mientras coordinamos el pago y la entrega por WhatsApp.`,
      },
    );
  }
  preguntas.push(
    {
      pregunta: "¿Cómo elijo el tamaño de mi pesebre?",
      respuesta:
        "Cada pesebre se vende en tamaños numerados (Nro 0, Nro 1, Nro 2…). Escríbenos la altura de tus figuras de San José o la Virgen María y te recomendamos el tamaño con la proporción adecuada.",
    },
    {
      pregunta: "¿Cómo puedo pagar?",
      respuesta:
        "Al confirmar tu pedido se abre WhatsApp para coordinar el pago con Yape, Plin o transferencia bancaria, y también la entrega.",
    },
  );
  return preguntas;
}

export function PreguntasFrecuentes({ configuracion }: { configuracion: ConfiguracionTienda | null }) {
  const preguntas = armarPreguntas(configuracion);

  return (
    <section aria-labelledby="preguntas-titulo" className="pb-16 sm:pb-24">
      <Container>
        <div className="text-center">
          <p className="flex items-center justify-center gap-2 text-xs font-semibold tracking-[0.2em] text-dorado-oscuro uppercase">
            <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} />
            Resolvemos tus dudas
          </p>
          <h2
            id="preguntas-titulo"
            className="mt-3 font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro sm:text-4xl"
          >
            Preguntas Frecuentes
          </h2>
          <p className="mx-auto mt-3 max-w-xl text-pretty text-tinta">
            Lo que más nos preguntan sobre envíos, reservas, tamaños y pagos.
          </p>
        </div>

        <div className="mt-10 grid items-start gap-4 md:grid-cols-2">
          {preguntas.map(({ pregunta, respuesta }, indice) => (
            <details key={pregunta} className="group rounded-lg bg-blanco shadow-tarjeta">
              <summary className="flex min-h-16 cursor-pointer list-none items-center gap-4 rounded-lg px-5 py-4 [&::-webkit-details-marker]:hidden">
                <span
                  aria-hidden
                  className="flex size-8 shrink-0 items-center justify-center rounded-full bg-dorado-suave/60 text-xs font-semibold text-dorado-oscuro tabular-nums"
                >
                  {String(indice + 1).padStart(2, "0")}
                </span>
                <span className="flex-1 font-serif text-lg leading-snug font-semibold text-marino-oscuro">
                  {pregunta}
                </span>
                <ChevronDown
                  aria-hidden
                  size={18}
                  strokeWidth={1.75}
                  className="shrink-0 text-tinta transition-transform duration-200 ease-out group-open:rotate-180 motion-reduce:transition-none"
                />
              </summary>
              <p className="px-5 pb-5 ps-17 text-sm leading-relaxed text-pretty text-tinta">{respuesta}</p>
            </details>
          ))}
        </div>
      </Container>
    </section>
  );
}
