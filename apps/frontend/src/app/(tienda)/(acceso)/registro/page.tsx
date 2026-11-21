import type { Metadata } from "next";

import { FormularioRegistro } from "@/components/auth/FormularioRegistro";
import { PlantillaAcceso } from "@/components/auth/PlantillaAcceso";

export const metadata: Metadata = {
  title: "Crear cuenta · Belenes Joshua",
};

export default function PaginaRegistro() {
  return (
    <PlantillaAcceso
      activa="registro"
      titulo="Crea tu cuenta de coleccionista"
      descripcion="Regístrate para recibir el certificado digital de tus obras, seguir tus envíos y acceder a la preventa anual de Navidad."
      pie={{
        pregunta: "¿Ya tienes una cuenta?",
        texto: "Inicia sesión para ver tus pedidos y tus piezas registradas.",
        accion: "Iniciar sesión",
        href: "/login",
      }}
    >
      <FormularioRegistro />
    </PlantillaAcceso>
  );
}
