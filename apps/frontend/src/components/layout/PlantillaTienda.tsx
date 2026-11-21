import type { ReactNode } from "react";

import { CarritoProvider } from "@/components/carrito/CarritoProvider";

import { Footer } from "./Footer";
import { Header } from "./Header";

/** Cabecera, contenido y pie de la tienda. El panel tiene su propia plantilla. */
export function PlantillaTienda({ children }: { children: ReactNode }) {
  return (
    <CarritoProvider>
      <Header />
      <main id="contenido" tabIndex={-1} className="flex-1">
        {children}
      </main>
      <Footer />
    </CarritoProvider>
  );
}
