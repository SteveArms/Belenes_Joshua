import type { Metadata } from "next";

import { AsesoriaWhatsapp } from "@/components/inicio/AsesoriaWhatsapp";
import { Beneficios } from "@/components/inicio/Beneficios";
import { CategoriasDestacadas } from "@/components/inicio/CategoriasDestacadas";
import { Hero } from "@/components/inicio/Hero";
import { Material } from "@/components/inicio/Material";
import { ProductosDestacados } from "@/components/inicio/ProductosDestacados";
import { Testimonio } from "@/components/inicio/Testimonio";

const TITULO = "Belenes Joshua · Pesebres y casas navideñas artesanales";
const DESCRIPCION =
  "Pesebres, casitas y adornos navideños hechos a mano en Arequipa con poliestireno de alta densidad. Envíos seguros a todo el Perú.";

export const metadata: Metadata = {
  title: { absolute: TITULO },
  description: DESCRIPCION,
  alternates: { canonical: "/" },
  openGraph: { title: TITULO, description: DESCRIPCION, url: "/" },
};

export default function Inicio() {
  return (
    <>
      <Hero />
      <Material />
      <ProductosDestacados />
      <CategoriasDestacadas />
      <Beneficios />
      <Testimonio />
      <AsesoriaWhatsapp />
    </>
  );
}
