"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { IconoCandado, IconoCorreo, IconoFlecha } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import {
  AYUDA_PASSWORD,
  esquemaRegistro,
  type DatosFormularioRegistro,
} from "@/lib/validacion/usuarios";

import { useAuth } from "./AuthProvider";
import {
  AlertaFormulario,
  aplicarErroresApi,
  BotonEnviar,
  CampoPassword,
  destinoTrasAcceso,
  useRedirigirSiHaySesion,
} from "./formulario";

const CAMPOS = ["first_name", "last_name", "email", "password"] as const;

export function FormularioRegistro() {
  const { registro } = useAuth();
  const router = useRouter();
  const marcarEnvio = useRedirigirSiHaySesion();
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioRegistro>({ resolver: zodResolver(esquemaRegistro) });

  async function enviar({ first_name, last_name, email, password }: DatosFormularioRegistro) {
    setErrorGeneral(null);
    marcarEnvio();
    try {
      await registro({ first_name, last_name, email, password });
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
      <div className="grid gap-5 sm:grid-cols-2">
        <Input
          etiqueta="Nombre"
          autoComplete="given-name"
          error={errors.first_name?.message}
          variante="relleno"
          {...register("first_name")}
        />
        <Input
          etiqueta="Apellido"
          autoComplete="family-name"
          error={errors.last_name?.message}
          variante="relleno"
          {...register("last_name")}
        />
      </div>

      <Input
        etiqueta="Correo electrónico"
        type="email"
        autoComplete="email"
        spellCheck={false}
        placeholder="nombre@ejemplo.com"
        icono={<IconoCorreo tamano={18} />}
        error={errors.email?.message}
        variante="relleno"
        {...register("email")}
      />

      <CampoPassword
        etiqueta="Contraseña"
        autoComplete="new-password"
        ayuda={AYUDA_PASSWORD}
        icono={<IconoCandado tamano={18} />}
        error={errors.password?.message}
        variante="relleno"
        {...register("password")}
      />

      <CampoPassword
        etiqueta="Confirmar contraseña"
        autoComplete="new-password"
        icono={<IconoCandado tamano={18} />}
        error={errors.confirmacion?.message}
        variante="relleno"
        {...register("confirmacion")}
      />

      <BotonEnviar enviando={isSubmitting}>
        Crear mi cuenta
        {!isSubmitting && <IconoFlecha tamano={18} />}
      </BotonEnviar>

      <AlertaFormulario mensaje={errorGeneral} />
    </form>
  );
}
