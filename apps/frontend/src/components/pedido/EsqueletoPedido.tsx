import { Container } from "@/components/ui/Container";

const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

export function EsqueletoPedido() {
  return (
    <Container className="flex flex-col items-center py-16">
      <div role="status" aria-label="Cargando tu pedido" className="flex w-full flex-col items-center">
        <div className={`size-16 rounded-xl ${tono}`} />
        <div className={`mt-6 h-10 w-full max-w-lg ${tono}`} />
        <div className={`mt-4 h-4 w-full max-w-md ${tono}`} />
        <div className={`mt-8 h-12 w-full max-w-md ${tono}`} />
        <div className={`mt-12 h-64 w-full rounded-lg ${tono}`} />
      </div>
    </Container>
  );
}
