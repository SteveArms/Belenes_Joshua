import type { Metadata } from "next";

import { FormularioLogin } from "@/components/auth/FormularioLogin";
import { PlantillaAcceso } from "@/components/auth/PlantillaAcceso";

export const metadata: Metadata = {
  title: "Iniciar sesión · Belenes Joshua",
};

export default function PaginaLogin() {
  return (
    <PlantillaAcceso
      activa="login"
      titulo="Te damos la bienvenida a Belenes Joshua"
      descripcion="Accede a tu cuenta para gestionar tus piezas de imaginería sacra, seguir tus envíos y acceder a la preventa anual de Navidad."
      pie={{
        pregunta: "¿No tienes una cuenta aún?",
        texto: "Regístrate para recibir el certificado digital de tus obras y descuentos de coleccionista.",
        accion: "Crear cuenta nueva",
        href: "/registro",
      }}
    >
      <FormularioLogin />
    </PlantillaAcceso>
  );
}
