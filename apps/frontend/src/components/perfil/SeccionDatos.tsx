"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { useAuth } from "@/components/auth/AuthProvider";
import {
  AlertaFormulario,
  alEnviarSinRepetir,
  aplicarErroresApi,
  BotonEnviar,
} from "@/components/auth/formulario";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/components/ui/Toast";
import { usuarios } from "@/lib/api";
import { esquemaPerfil, type DatosFormularioPerfil } from "@/lib/validacion/usuarios";
import type { Usuario } from "@/types/usuario";

import { EncabezadoSeccion } from "./EncabezadoSeccion";

const CAMPOS = ["first_name", "last_name", "telefono"] as const;

export function SeccionDatos({ usuario }: { usuario: Usuario }) {
  const { actualizarUsuario } = useAuth();
  const toast = useToast();
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioPerfil>({
    resolver: zodResolver(esquemaPerfil),
    defaultValues: {
      first_name: usuario.first_name,
      last_name: usuario.last_name,
      telefono: usuario.telefono,
    },
  });

  async function guardar(datos: DatosFormularioPerfil) {
    setErrorGeneral(null);
    try {
      const actualizado = await usuarios.actualizarPerfil(datos);
      actualizarUsuario(actualizado);
      reset({
        first_name: actualizado.first_name,
        last_name: actualizado.last_name,
        telefono: actualizado.telefono,
      });
      toast.exito("Datos personales guardados.");
    } catch (error) {
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS));
    }
  }

  return (
    <section aria-labelledby="titulo-datos" id="datos" className="scroll-mt-6">
      <EncabezadoSeccion id="titulo-datos" antetitulo="Tu ficha" titulo="Datos personales" />
      <Card className="mt-5">
        <form
          noValidate
          onSubmit={alEnviarSinRepetir(isSubmitting, handleSubmit(guardar))}
          className="flex flex-col gap-5"
        >
          <div className="grid gap-5 sm:grid-cols-2">
            <Input
              etiqueta="Nombre"
              autoComplete="given-name"
              error={errors.first_name?.message}
              {...register("first_name")}
            />
            <Input
              etiqueta="Apellido"
              autoComplete="family-name"
              error={errors.last_name?.message}
              {...register("last_name")}
            />
            <Input
              etiqueta="Teléfono"
              type="tel"
              autoComplete="tel"
              placeholder="+51 999 888 777"
              error={errors.telefono?.message}
              {...register("telefono")}
            />
            <Input
              etiqueta="Correo electrónico"
              type="email"
              value={usuario.email}
              readOnly
              ayuda="El correo identifica tu cuenta y no se puede cambiar aquí."
            />
          </div>

          <BotonEnviar enviando={isSubmitting} tamano="md" className="sm:w-auto sm:self-start">
            Guardar cambios
          </BotonEnviar>

          <AlertaFormulario mensaje={errorGeneral} />
        </form>
      </Card>
    </section>
  );
}
