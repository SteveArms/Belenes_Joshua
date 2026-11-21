import { Button } from "@/components/ui/Button";
import { IconoAlerta } from "@/components/ui/Iconos";

/** Error al cargar una sección, con la opción de reintentar. */
export function EstadoError({ mensaje, alReintentar }: { mensaje: string; alReintentar?: () => void }) {
  return (
    <div
      role="alert"
      className="flex flex-col items-center gap-4 rounded-lg border border-transparent bg-blanco px-6 py-12 text-center shadow-tarjeta"
    >
      <span className="inline-flex size-12 items-center justify-center rounded-full bg-peligro-suave text-peligro">
        <IconoAlerta tamano={22} />
      </span>
      <p className="max-w-md text-pretty text-tinta">{mensaje}</p>
      {alReintentar && (
        <Button variante="outline" onClick={alReintentar}>
          Reintentar
        </Button>
      )}
    </div>
  );
}
