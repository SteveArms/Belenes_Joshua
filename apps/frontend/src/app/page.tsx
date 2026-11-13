import { EstadoConexion } from "@/components/EstadoConexion";
import { Beneficios } from "@/components/inicio/Beneficios";
import { Hero } from "@/components/inicio/Hero";

// Página temporal: se sustituirá por la portada de la tienda.
export default function Inicio() {
  return (
    <>
      <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6">
        <h2 className="text-3xl leading-tight font-bold text-marino-oscuro text-balance font-serif">
          Estado de la conexión
        </h2>
        <p className="mt-2 max-w-prose text-pretty text-tinta">
          Página temporal que comprueba si el frontend llega a la API de Django y a su base de datos.
        </p>
        <div className="mt-8">
          <EstadoConexion />
        </div>
      </div>
      {/* Revisión temporal de las secciones del Inicio (se ordenarán en la Fase 6). */}
      <Hero />
      <Beneficios />
    </>
  );
}
