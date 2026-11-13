import Link from "next/link";

import { clasesBoton } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";

interface PropsEstadoSinDatos {
  mensaje: string;
}

export function EstadoSinDatos({ mensaje }: PropsEstadoSinDatos) {
  return (
    <Card className="mt-10 flex flex-col items-center text-center">
      <p className="max-w-md text-pretty text-tinta">{mensaje}</p>
      <Link href="/catalogo" className={clasesBoton({ variante: "outline", className: "mt-5" })}>
        Ver catálogo
      </Link>
    </Card>
  );
}
