import { Clock, ExternalLink, MapPin, Map as IconoMapa, Signpost } from "lucide-react";
import type { ReactNode } from "react";

import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import type { ConfiguracionTienda } from "@/types/facturacion";

import { enlaceGoogleMaps } from "./enlaces";
import { Encabezado } from "./Encabezado";

function Paso({ icono, titulo, texto }: { icono: ReactNode; titulo: string; texto: string }) {
  return (
    <li className="flex gap-3">
      <span className="mt-0.5 shrink-0 text-dorado-oscuro">{icono}</span>
      <p className="text-sm leading-relaxed text-pretty text-tinta">
        <span className="font-semibold text-marino-oscuro">{titulo}: </span>
        {texto}
      </p>
    </li>
  );
}

export function Ubicacion({ configuracion }: { configuracion: ConfiguracionTienda }) {
  const { direccion_local, referencia_local, horario_atencion, url_mapa_embed } = configuracion;
  const tieneDatos = Boolean(direccion_local || horario_atencion);
  if (!tieneDatos && !url_mapa_embed) return null;
  const enlaceMaps = enlaceGoogleMaps(configuracion);

  return (
    <section aria-labelledby="ubicacion-titulo" className="pb-16 sm:pb-20">
      <Container>
        <Card className="sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <Encabezado
              id="ubicacion-titulo"
              icono={<IconoMapa aria-hidden size={20} strokeWidth={1.75} />}
              antetitulo="Ubicación"
              titulo="Dónde nos encontramos"
            />
            {enlaceMaps && (
              <a
                href={enlaceMaps}
                target="_blank"
                rel="noopener noreferrer"
                className={clasesBoton({ tamano: "sm", className: "max-sm:w-full" })}
              >
                <ExternalLink aria-hidden size={14} strokeWidth={2} />
                Abrir en Google Maps
                <span className="sr-only"> (se abre en otra pestaña)</span>
              </a>
            )}
          </div>

          <div
            className={`mt-6 grid gap-6 ${url_mapa_embed && tieneDatos ? "lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]" : ""}`}
          >
            {url_mapa_embed && (
              <div className="overflow-hidden rounded-md border border-linea bg-crema">
                <iframe
                  src={url_mapa_embed}
                  title="Mapa con la ubicación del local de Belenes Joshua"
                  loading="lazy"
                  referrerPolicy="no-referrer-when-downgrade"
                  allowFullScreen
                  className="block h-80 w-full border-0 lg:h-full lg:min-h-96"
                />
              </div>
            )}
            {tieneDatos && (
              <div className="rounded-md bg-crema p-6">
                <h3 className="font-serif text-lg font-bold text-marino-oscuro">
                  {direccion_local ? "Cómo llegar" : "Cuándo visitarnos"}
                </h3>
                <ul className="mt-4 flex flex-col gap-4">
                  {direccion_local && (
                    <Paso
                      icono={<MapPin aria-hidden size={16} strokeWidth={1.75} />}
                      titulo="Dirección"
                      texto={direccion_local}
                    />
                  )}
                  {direccion_local && referencia_local && (
                    <Paso
                      icono={<Signpost aria-hidden size={16} strokeWidth={1.75} />}
                      titulo="Referencia"
                      texto={referencia_local}
                    />
                  )}
                  {horario_atencion && (
                    <Paso
                      icono={<Clock aria-hidden size={16} strokeWidth={1.75} />}
                      titulo="Horario"
                      texto={horario_atencion}
                    />
                  )}
                </ul>
              </div>
            )}
          </div>
        </Card>
      </Container>
    </section>
  );
}
