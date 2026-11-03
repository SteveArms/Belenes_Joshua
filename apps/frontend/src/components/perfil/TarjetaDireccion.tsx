import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { IconoCargando, IconoCasa, IconoLapiz, IconoPapelera, IconoPin } from "@/components/ui/Iconos";
import type { Direccion } from "@/types/usuario";

interface PropsTarjetaDireccion {
  direccion: Direccion;
  marcando: boolean;
  alEditar: () => void;
  alEliminar: () => void;
  alMarcarPrincipal: () => void;
}

export function TarjetaDireccion({
  direccion,
  marcando,
  alEditar,
  alEliminar,
  alMarcarPrincipal,
}: PropsTarjetaDireccion) {
  const { es_principal: principal } = direccion;
  const nombreAccesible = <span className="sr-only"> {direccion.direccion}</span>;

  return (
    <article
      className={`flex h-full flex-col rounded-lg border bg-blanco p-5 shadow-tarjeta ${
        principal ? "border-transparent border-s-4 border-s-dorado" : "border-transparent"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        {principal ? (
          <Badge>Dirección principal</Badge>
        ) : (
          <span className="text-xs font-semibold tracking-wider text-tinta uppercase">
            Dirección alternativa
          </span>
        )}
        <IconoCasa tamano={18} className="shrink-0 text-dorado-oscuro" />
      </div>

      <h3 className="mt-3 font-medium text-pretty break-words text-marino-oscuro">{direccion.direccion}</h3>
      <p className="mt-1 text-sm text-tinta">
        {direccion.ciudad}, {direccion.departamento}
      </p>
      <p className="mt-1 text-sm text-pretty text-tinta">
        Recibe: {direccion.nombre_destinatario} · Tel. {direccion.telefono}
      </p>

      {direccion.referencia && (
        <div className="mt-4 flex gap-2 rounded-md bg-crema p-3 text-sm text-tinta">
          <IconoPin tamano={16} className="mt-0.5 shrink-0 text-dorado-oscuro" />
          <p className="text-pretty break-words">
            <span className="font-medium text-marino-oscuro">Referencia: </span>
            {direccion.referencia}
          </p>
        </div>
      )}

      <div className="mt-auto flex flex-wrap justify-end gap-2 pt-5">
        <Button variante="outline" tamano="sm" onClick={alEliminar}>
          <IconoPapelera tamano={14} />
          Eliminar{nombreAccesible}
        </Button>
        <Button variante="outline" tamano="sm" onClick={alEditar}>
          <IconoLapiz tamano={14} />
          Editar{nombreAccesible}
        </Button>
        {!principal && (
          <Button
            tamano="sm"
            aria-disabled={marcando || undefined}
            onClick={() => !marcando && alMarcarPrincipal()}
          >
            Hacer principal{nombreAccesible}
            {marcando && <IconoCargando tamano={14} />}
          </Button>
        )}
      </div>
    </article>
  );
}
