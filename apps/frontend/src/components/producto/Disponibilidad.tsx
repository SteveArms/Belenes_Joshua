"use client";

import { useVarianteElegida } from "@/lib/catalogo/useVarianteElegida";
import type { MapaDisponibilidad } from "@/lib/catalogo/variantes";
import type { Variante } from "@/types/catalogo";
import type { EstadoStock } from "@/types/inventario";

const ESTADOS: Record<EstadoStock, { texto: string; clases: string; punto: string }> = {
  disponible: { texto: "Disponible", clases: "text-olivo-oscuro", punto: "bg-olivo" },
  pocas_unidades: {
    texto: "¡Quedan pocas unidades!",
    clases: "text-dorado-oscuro",
    punto: "bg-dorado",
  },
  agotado: { texto: "Agotado", clases: "text-peligro", punto: "bg-peligro" },
};

/** Sin estado (la API de inventario falló) no se muestra nada. */
export function Disponibilidad({ estado }: { estado: EstadoStock | null }) {
  if (!estado) return null;
  const { texto, clases, punto } = ESTADOS[estado];
  return (
    <div className="border-t border-linea bg-crema/70 px-5 py-3 sm:px-6">
      <p aria-live="polite" className={`flex items-center gap-2.5 text-sm font-medium ${clases}`}>
        <span aria-hidden className={`size-2.5 rounded-full ${punto}`} />
        {texto}
      </p>
    </div>
  );
}

export function DisponibilidadElegida({
  variantes,
  disponibilidad,
}: {
  variantes: Variante[];
  disponibilidad: MapaDisponibilidad;
}) {
  const { disponibilidad: actual } = useVarianteElegida(variantes, disponibilidad);
  return <Disponibilidad estado={actual?.estado ?? null} />;
}
