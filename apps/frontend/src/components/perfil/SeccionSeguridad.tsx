"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";

import {
  AlertaFormulario,
  alEnviarSinRepetir,
  aplicarErroresApi,
  BotonEnviar,
  CampoPassword,
} from "@/components/auth/formulario";
import { Card } from "@/components/ui/Card";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi, usuarios } from "@/lib/api";
import {
  AYUDA_PASSWORD,
  esquemaCambioPassword,
  type DatosFormularioCambioPassword,
} from "@/lib/validacion/usuarios";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

const CAMPOS = ["password_actual", "password_nueva"] as const;

export function SeccionSeguridad() {
  const toast = useToast();
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioCambioPassword>({ resolver: zodResolver(esquemaCambioPassword) });

  async function cambiar({ password_actual, password_nueva }: DatosFormularioCambioPassword) {
    setErrorGeneral(null);
    try {
      await usuarios.cambiarPassword({ password_actual, password_nueva });
      reset();
      toast.exito("Contraseña cambiada. Se cerró la sesión en tus otros dispositivos.");
    } catch (error) {
      // Este error es de un campo concreto, aunque el backend lo envíe como error general.
      if (error instanceof ErrorApi && error.codigo === "password_actual_incorrecta") {
        setError("password_actual", { type: "servidor", message: error.detalle }, { shouldFocus: true });
        return;
      }
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS));
    }
  }

  return (
    <section aria-labelledby="titulo-seguridad" id="seguridad" className="scroll-mt-6">
      <EncabezadoSeccion
        id="titulo-seguridad"
        antetitulo="Seguridad"
        titulo="Cambiar contraseña"
        descripcion="Al cambiarla se cierra la sesión en tus otros dispositivos."
      />
      <Card className="mt-5">
        <form
          noValidate
          onSubmit={alEnviarSinRepetir(isSubmitting, handleSubmit(cambiar))}
          className="flex flex-col gap-5"
        >
          <CampoPassword
            etiqueta="Contraseña actual"
            autoComplete="current-password"
            error={errors.password_actual?.message}
            classNameContenedor="sm:max-w-[calc(50%-0.625rem)]"
            {...register("password_actual")}
          />
          <div className="grid gap-5 sm:grid-cols-2">
            <CampoPassword
              etiqueta="Contraseña nueva"
              autoComplete="new-password"
              ayuda={AYUDA_PASSWORD}
              error={errors.password_nueva?.message}
              {...register("password_nueva")}
            />
            <CampoPassword
              etiqueta="Confirmar contraseña nueva"
              autoComplete="new-password"
              error={errors.confirmacion?.message}
              {...register("confirmacion")}
            />
          </div>

          <BotonEnviar enviando={isSubmitting} tamano="md" className="sm:w-auto sm:self-start">
            Cambiar contraseña
          </BotonEnviar>

          <AlertaFormulario mensaje={errorGeneral} />
        </form>
      </Card>
    </section>
  );
}
