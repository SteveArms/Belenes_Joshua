import { EstadoConexion } from "@/components/EstadoConexion";

// Página temporal: se sustituirá por la portada de la tienda.
export default function Inicio() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6">
      <h1 className="text-3xl leading-tight font-bold text-marino-oscuro text-balance font-serif">
        Estado de la conexión
      </h1>
      <p className="mt-2 max-w-prose text-pretty text-tinta">
        Página temporal que comprueba si el frontend llega a la API de Django y a su base de datos.
      </p>
      <div className="mt-8">
        <EstadoConexion />
      </div>
    </div>
  );
}
