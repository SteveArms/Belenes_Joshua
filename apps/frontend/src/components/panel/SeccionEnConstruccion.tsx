import { EstadoVacio } from "./TablaDatos";

/** Hueco de las secciones que llegan en las próximas fases. */
export function SeccionEnConstruccion({ descripcion }: { descripcion: string }) {
  return (
    <div className="mt-8 rounded-lg border border-transparent bg-blanco px-6 py-14 shadow-tarjeta">
      <EstadoVacio titulo="Sección en preparación" descripcion={descripcion} />
    </div>
  );
}
