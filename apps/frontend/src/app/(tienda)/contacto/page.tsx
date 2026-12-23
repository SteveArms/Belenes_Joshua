import { MapPin, Sparkle } from "lucide-react";
import type { Metadata } from "next";

import { CIUDAD, enlaceWhatsapp } from "@/components/contacto/enlaces";
import { FormularioContacto } from "@/components/contacto/FormularioContacto";
import { TarjetaCanales, TarjetaLocal } from "@/components/contacto/InformacionContacto";
import { PreguntasFrecuentes } from "@/components/contacto/PreguntasFrecuentes";
import { Ubicacion } from "@/components/contacto/Ubicacion";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import { obtenerConfiguracionTienda } from "@/lib/api/tienda";

export async function generateMetadata(): Promise<Metadata> {
  const resultado = await obtenerConfiguracionTienda();
  const direccion = resultado.ok ? resultado.datos.direccion_local : "";
  const ubicacion = direccion ? `${direccion}, ${CIUDAD}` : CIUDAD;
  return {
    title: "Contacto",
    description: `Escríbenos por WhatsApp o desde el formulario, o visítanos en ${ubicacion}. Te asesoramos para elegir tu pesebre y sus complementos.`,
    alternates: { canonical: "/contacto" },
  };
}

export default async function PaginaContacto() {
  const resultado = await obtenerConfiguracionTienda();
  const configuracion = resultado.ok ? resultado.datos : null;

  return (
    <>
      <section className="luz-vela pt-10 pb-12 text-center sm:pt-14 sm:pb-16">
        <Container>
          <p className="inline-flex items-center gap-2 rounded-full bg-dorado-suave/50 px-3 py-1 text-xs font-semibold tracking-[0.16em] text-dorado-oscuro uppercase">
            <MapPin aria-hidden size={12} strokeWidth={2} />
            Tienda y taller en Arequipa
          </p>
          <h1 className="mx-auto mt-5 max-w-3xl font-serif text-4xl leading-[1.1] font-bold tracking-[-0.01em] text-balance text-marino-oscuro sm:text-5xl">
            Ponte en Contacto con Nuestro Taller
          </h1>
          <p className="mx-auto mt-5 max-w-2xl leading-relaxed text-pretty text-tinta">
            Te ayudamos a elegir el tamaño de tu pesebre y sus complementos, y resolvemos tus dudas
            sobre pedidos, modelos personalizados y pagos.
          </p>
          <p className="mt-6 flex items-center justify-center gap-2 text-xs font-semibold tracking-[0.2em] whitespace-nowrap text-dorado-oscuro uppercase sm:gap-3">
            <span aria-hidden className="h-px w-6 bg-dorado sm:w-10" />
            <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} className="shrink-0" />
            Asesoría personalizada
            <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} className="shrink-0" />
            <span aria-hidden className="h-px w-6 bg-dorado sm:w-10" />
          </p>
        </Container>
      </section>

      <Container className="grid gap-8 pb-16 sm:pb-20 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:items-start">
        <Card className="relative sm:p-8">
          <FormularioContacto
            enlaceWhatsapp={configuracion ? enlaceWhatsapp(configuracion.numero_whatsapp) : null}
          />
        </Card>
        {configuracion && (
          <div className="flex flex-col gap-8">
            <TarjetaLocal configuracion={configuracion} />
            <TarjetaCanales configuracion={configuracion} />
          </div>
        )}
      </Container>

      {configuracion && <Ubicacion configuracion={configuracion} />}
      <PreguntasFrecuentes configuracion={configuracion} />
    </>
  );
}
