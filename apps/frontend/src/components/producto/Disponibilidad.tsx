export function Disponibilidad() {
  // TODO(Día 4): leer del módulo de inventario el stock de la variante elegida (el stock es por tamaño, no por producto).
  return (
    <p className="flex items-center gap-2.5 text-sm font-medium text-olivo-oscuro">
      <span aria-hidden className="size-2.5 rounded-full bg-olivo" />
      Disponible
    </p>
  );
}
