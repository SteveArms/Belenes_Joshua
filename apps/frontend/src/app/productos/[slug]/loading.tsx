import { Container } from "@/components/ui/Container";

const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

export default function CargandoProducto() {
  return (
    <Container className="pt-6 pb-16 sm:pt-8" role="status" aria-label="Cargando el producto">
      <div className={`h-3 w-64 ${tono}`} />
      <div className="mt-6 grid gap-8 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)] lg:gap-12">
        <div className={`aspect-[4/5] rounded-lg ${tono}`} />
        <div className="flex flex-col gap-4">
          <div className={`h-3 w-32 ${tono}`} />
          <div className={`h-10 w-4/5 ${tono}`} />
          <div className={`mt-4 h-36 w-full rounded-lg ${tono}`} />
          <div className={`mt-4 h-24 w-full ${tono}`} />
          <div className={`mt-4 h-12 w-full ${tono}`} />
        </div>
      </div>
    </Container>
  );
}
