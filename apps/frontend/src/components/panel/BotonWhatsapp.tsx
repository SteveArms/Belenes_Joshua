import { IconoMensaje } from "@/components/ui/Iconos";

/** Abre el chat de WhatsApp con el cliente en otra pestaña. */
export function BotonWhatsapp({ href, texto = "Abrir WhatsApp" }: { href: string; texto?: string }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex min-h-14 w-full items-center justify-center gap-3 rounded-sm border border-olivo bg-olivo-oscuro px-6 text-sm font-semibold tracking-[0.1em] text-blanco uppercase transition-[background-color,scale] duration-150 ease-out hover:bg-olivo-oscuro/90 motion-safe:active:scale-[0.96]"
    >
      <IconoMensaje tamano={22} />
      {texto}
      <span className="sr-only">(se abre en otra pestaña)</span>
    </a>
  );
}
