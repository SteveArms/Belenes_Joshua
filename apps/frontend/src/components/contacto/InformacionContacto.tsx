import { ChevronRight, Clock, Mail, MapPin, MessagesSquare, Phone, Store } from "lucide-react";
import type { ReactNode } from "react";

import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import {
  IconoFacebook,
  IconoInstagram,
  IconoTiktok,
  IconoWhatsapp,
} from "@/components/ui/Iconos";
import type { ConfiguracionTienda } from "@/types/facturacion";

import { enlaceTelefono, enlaceWhatsapp, redesSociales } from "./enlaces";

const ICONOS_REDES = { Facebook: IconoFacebook, Instagram: IconoInstagram, TikTok: IconoTiktok };

interface PropsEncabezado {
  id: string;
  icono: ReactNode;
  antetitulo: string;
  titulo: string;
}

export function Encabezado({ id, icono, antetitulo, titulo }: PropsEncabezado) {
  return (
    <div className="flex items-center gap-4">
      <span className="flex size-11 shrink-0 items-center justify-center rounded-sm bg-dorado-suave/60 text-dorado-oscuro">
        {icono}
      </span>
      <div>
        <p className="text-xs font-semibold tracking-[0.16em] text-dorado-oscuro uppercase">{antetitulo}</p>
        <h2 id={id} className="mt-0.5 font-serif text-xl leading-snug font-bold text-marino-oscuro">{titulo}</h2>
      </div>
    </div>
  );
}

function Dato({ icono, titulo, children }: { icono: ReactNode; titulo: string; children: ReactNode }) {
  return (
    <div className="flex gap-3">
      <span className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-full bg-crema text-marino">
        {icono}
      </span>
      <div className="min-w-0">
        <p className="font-semibold text-marino-oscuro">{titulo}</p>
        <div className="mt-0.5 text-sm leading-relaxed text-pretty text-tinta">{children}</div>
      </div>
    </div>
  );
}

export function TarjetaLocal({ configuracion }: { configuracion: ConfiguracionTienda }) {
  const { direccion_local, referencia_local, horario_atencion } = configuracion;
  if (!direccion_local && !horario_atencion) return null;

  return (
    <Card as="section" aria-labelledby="local-titulo" className="sm:p-8">
      <Encabezado
        id="local-titulo"
        icono={<Store aria-hidden size={20} strokeWidth={1.75} />}
        antetitulo="Visítanos"
        titulo="Nuestro local"
      />
      <div className="mt-6 flex flex-col gap-5">
        {direccion_local && (
          <Dato icono={<MapPin aria-hidden size={16} strokeWidth={1.75} />} titulo={direccion_local}>
            {referencia_local && <p>{referencia_local}</p>}
          </Dato>
        )}
        {horario_atencion && (
          <Dato icono={<Clock aria-hidden size={16} strokeWidth={1.75} />} titulo="Horario de atención">
            <p>{horario_atencion}</p>
          </Dato>
        )}
      </div>
    </Card>
  );
}

const claseCanal =
  "flex min-h-16 items-center gap-3 rounded-md bg-crema p-3 transition-colors duration-150 hover:bg-dorado-suave/40";

export function TarjetaCanales({ configuracion }: { configuracion: ConfiguracionTienda }) {
  const whatsapp = enlaceWhatsapp(configuracion.numero_whatsapp);
  const { telefono_contacto: telefono, email_contacto: email } = configuracion;
  const redes = redesSociales(configuracion);
  if (!whatsapp && !telefono && !email && redes.length === 0) return null;

  return (
    <Card as="section" aria-labelledby="canales-titulo" className="sm:p-8">
      <Encabezado
        id="canales-titulo"
        icono={<MessagesSquare aria-hidden size={20} strokeWidth={1.75} />}
        antetitulo="Atención directa"
        titulo="Canales de contacto"
      />

      {whatsapp && (
        <a
          href={whatsapp}
          target="_blank"
          rel="noopener noreferrer"
          className={clasesBoton({ variante: "secundario", tamano: "lg", className: "mt-6 w-full" })}
        >
          <IconoWhatsapp tamano={18} className="shrink-0" />
          Escríbenos por WhatsApp
          <span className="sr-only"> (se abre en otra pestaña)</span>
        </a>
      )}

      {(telefono || email) && (
        <ul className="mt-4 grid gap-3">
          {telefono && (
            <li>
              <a href={enlaceTelefono(telefono)} className={claseCanal}>
                <span className="flex size-9 shrink-0 items-center justify-center rounded-sm bg-marino text-blanco">
                  <Phone aria-hidden size={16} strokeWidth={1.75} />
                </span>
                <span className="min-w-0">
                  <span className="block text-xs font-semibold tracking-wider text-tinta uppercase">Teléfono</span>
                  <span className="block font-semibold text-marino-oscuro tabular-nums">{telefono}</span>
                </span>
              </a>
            </li>
          )}
          {email && (
            <li>
              <a href={`mailto:${email}`} className={claseCanal}>
                <span className="flex size-9 shrink-0 items-center justify-center rounded-sm bg-dorado-suave text-dorado-oscuro">
                  <Mail aria-hidden size={16} strokeWidth={1.75} />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block text-xs font-semibold tracking-wider text-tinta uppercase">Correo</span>
                  <span className="block font-semibold break-all text-marino-oscuro">{email}</span>
                </span>
                <ChevronRight aria-hidden size={18} strokeWidth={1.75} className="shrink-0 text-tinta rtl:rotate-180" />
              </a>
            </li>
          )}
        </ul>
      )}

      {redes.length > 0 && (
        <div className="mt-6 flex flex-wrap items-center gap-x-4 gap-y-3 border-t border-linea pt-5">
          <p className="text-xs font-semibold tracking-wider text-tinta uppercase">Síguenos</p>
          <ul className="flex gap-2">
            {redes.map(({ nombre, url }) => {
              const Icono = ICONOS_REDES[nombre];
              return (
                <li key={nombre}>
                  <a
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={`${nombre} de Belenes Joshua (se abre en otra pestaña)`}
                    className="flex size-11 items-center justify-center rounded-sm border border-linea text-marino transition-colors duration-150 hover:border-marino hover:bg-marino hover:text-blanco"
                  >
                    <Icono tamano={20} />
                  </a>
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </Card>
  );
}
