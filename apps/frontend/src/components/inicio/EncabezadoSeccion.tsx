import { Sparkle } from "lucide-react";
import type { ReactNode } from "react";

const tonos = {
  claro: { antetitulo: "text-dorado-oscuro", titulo: "text-marino-oscuro", descripcion: "text-tinta" },
  oscuro: { antetitulo: "text-dorado-suave", titulo: "text-blanco", descripcion: "text-bruma" },
};

interface PropsEncabezadoSeccion {
  /** id del h2, para el aria-labelledby de la sección. */
  id: string;
  antetitulo: string;
  titulo: string;
  descripcion?: ReactNode;
  alineacion?: "centro" | "inicio";
  tono?: keyof typeof tonos;
  className?: string;
}

export function EncabezadoSeccion({
  id,
  antetitulo,
  titulo,
  descripcion,
  alineacion = "centro",
  tono = "claro",
  className = "",
}: PropsEncabezadoSeccion) {
  const centrado = alineacion === "centro";
  const colores = tonos[tono];
  const destello = <Sparkle aria-hidden size={10} fill="currentColor" strokeWidth={0} className="shrink-0" />;

  return (
    <div className={`${centrado ? "mx-auto max-w-2xl text-center" : "max-w-2xl"} ${className}`}>
      <p
        className={`flex items-center gap-2 text-xs font-semibold tracking-[0.2em] uppercase ${centrado ? "justify-center" : ""} ${colores.antetitulo}`}
      >
        {destello}
        {antetitulo}
        {centrado ? destello : null}
      </p>
      <h2
        id={id}
        className={`mt-3 font-serif text-3xl leading-tight font-bold tracking-[-0.01em] text-balance sm:text-4xl ${colores.titulo}`}
      >
        {titulo}
      </h2>
      {descripcion ? (
        <p className={`mt-3 text-pretty ${centrado ? "mx-auto max-w-xl" : ""} ${colores.descripcion}`}>
          {descripcion}
        </p>
      ) : null}
    </div>
  );
}
