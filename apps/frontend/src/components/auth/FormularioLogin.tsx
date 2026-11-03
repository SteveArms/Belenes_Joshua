"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { IconoCandado, IconoCorreo, IconoFlecha } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { esquemaLogin, type DatosFormularioLogin } from "@/lib/validacion/usuarios";

import { useAuth } from "./AuthProvider";
import {
  AlertaFormulario,
  aplicarErroresApi,
  BotonEnviar,
  CampoPassword,
  destinoTrasAcceso,
  useRedirigirSiHaySesion,
} from "./formulario";

const CAMPOS = ["email", "password"] as const;

export function FormularioLogin() {
  const { login } = useAuth();
  const router = useRouter();
  const marcarEnvio = useRedirigirSiHaySesion();
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioLogin>({ resolver: zodResolver(esquemaLogin) });

  async function enviar(datos: DatosFormularioLogin) {
    setErrorGeneral(null);
    marcarEnvio();
    try {
      await login(datos);
      router.replace(destinoTrasAcceso());
    } catch (error) {
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS));
    }
  }

  return (
    <form
      noValidate
      onSubmit={(evento) => {
        if (isSubmitting) return evento.preventDefault();
        return handleSubmit(enviar)(evento);
      }}
      className="flex flex-col gap-5"
    >
      <Input
        etiqueta="Correo electrónico"
        type="email"
        autoComplete="username"
        spellCheck={false}
        placeholder="nombre@ejemplo.com"
        icono={<IconoCorreo tamano={18} />}
        error={errors.email?.message}
        variante="relleno"
        {...register("email")}
      />

      <CampoPassword
        etiqueta="Contraseña"
        autoComplete="current-password"
        icono={<IconoCandado tamano={18} />}
        error={errors.password?.message}
        variante="relleno"
        accionEtiqueta={
          <Link
            href="/recuperar-password"
            className="text-sm font-medium text-dorado-oscuro underline-offset-4 hover:underline"
          >
            ¿Olvidaste tu contraseña?
          </Link>
        }
        {...register("password")}
      />

      <BotonEnviar enviando={isSubmitting}>
        Ingresar a mi cuenta
        {!isSubmitting && <IconoFlecha tamano={18} />}
      </BotonEnviar>

      <AlertaFormulario mensaje={errorGeneral} />
    </form>
  );
}
