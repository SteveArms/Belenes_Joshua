const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

export function EsqueletoProductos({ cantidad = 6 }: { cantidad?: number }) {
  return (
    <ul aria-hidden className="mt-6 grid grid-cols-2 gap-4 sm:gap-6 xl:grid-cols-3">
      {Array.from({ length: cantidad }, (_, indice) => (
        <li key={indice} className="overflow-hidden rounded-lg bg-blanco shadow-tarjeta">
          <div className={`aspect-square ${tono} rounded-none`} />
          <div className="flex flex-col gap-3 p-5">
            <div className={`h-3 w-1/3 ${tono}`} />
            <div className={`h-5 w-4/5 ${tono}`} />
            <div className={`mt-4 h-6 w-1/2 ${tono}`} />
            <div className={`h-10 w-full ${tono}`} />
          </div>
        </li>
      ))}
    </ul>
  );
}
