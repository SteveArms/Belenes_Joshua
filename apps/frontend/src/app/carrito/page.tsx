import type { Metadata } from "next";

import { PaginaCarrito } from "@/components/carrito/PaginaCarrito";

export const metadata: Metadata = {
  title: "Carrito",
  robots: { index: false, follow: false },
};

export default function Carrito() {
  return <PaginaCarrito />;
}
