"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";

import {
  AlertaFormulario,
  alEnviarSinRepetir,
  aplicarErroresApi,
  BotonEnviar,
} from "@/components/auth/formulario";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { esquemaDireccion, type DatosFormularioDireccion } from "@/lib/validacion/usuarios";
import type { Direccion } from "@/types/usuario";

const CAMPOS = [
  "nombre_destinatario",
  "direccion",
  "ciudad",
  "departamento",
  "referencia",
  "telefono",
  "es_principal",
] as const;

interface PropsFormularioDireccion {
  inicial?: Direccion;
  /** Valor inicial de "principal" al crear (la primera dirección conviene que lo sea). */
  principalPorDefecto?: boolean;
  alGuardar: (datos: DatosFormularioDireccion) => Promise<void>;
  alCancelar: () => void;
}

export function FormularioDireccion({
  inicial,
  principalPorDefecto = false,
  alGuardar,
  alCancelar,
}: PropsFormularioDireccion) {
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioDireccion>({
    resolver: zodResolver(esquemaDireccion),
    defaultValues: {
      nombre_destinatario: inicial?.nombre_destinatario ?? "",
      direccion: inicial?.direccion ?? "",
      ciudad: inicial?.ciudad ?? "",
      departamento: inicial?.departamento ?? "",
      referencia: inicial?.referencia ?? "",
      telefono: inicial?.telefono ?? "",
      es_principal: inicial?.es_principal ?? principalPorDefecto,
    },
  });

  async function guardar(datos: DatosFormularioDireccion) {
    setErrorGeneral(null);
    try {
      await alGuardar(datos);
    } catch (error) {
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS));
    }
  }

  return (
    <form
      noValidate
      onSubmit={alEnviarSinRepetir(isSubmitting, handleSubmit(guardar))}
      className="flex flex-col gap-5"
    >
      <Input
        etiqueta="Dirección"
        autoComplete="shipping street-address"
        placeholder="Av. Los Pinos 123, dpto. 402"
        error={errors.direccion?.message}
        {...register("direccion")}
      />
      <div className="grid gap-5 sm:grid-cols-2">
        <Input
          etiqueta="Ciudad"
          autoComplete="shipping address-level2"
          error={errors.ciudad?.message}
          {...register("ciudad")}
        />
        <Input
          etiqueta="Departamento"
          autoComplete="shipping address-level1"
          error={errors.departamento?.message}
          {...register("departamento")}
        />
        <Input
          etiqueta="Quién recibe"
          autoComplete="shipping name"
          error={errors.nombre_destinatario?.message}
          {...register("nombre_destinatario")}
        />
        <Input
          etiqueta="Teléfono de contacto"
          type="tel"
          autoComplete="shipping tel"
          placeholder="+51 999 888 777"
          error={errors.telefono?.message}
          {...register("telefono")}
        />
      </div>
      <Input
        etiqueta="Referencia (opcional)"
        placeholder="Frente al parque, timbre 2"
        ayuda="Indicaciones para el repartidor o para el manejo de piezas delicadas."
        error={errors.referencia?.message}
        {...register("referencia")}
      />

      <label className="flex min-h-10 items-center gap-3 text-sm text-tinta">
        <input type="checkbox" className="size-4 accent-marino" {...register("es_principal")} />
        Usar como dirección principal de entrega
      </label>

      <AlertaFormulario mensaje={errorGeneral} />

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <Button variante="outline" onClick={alCancelar}>
          Cancelar
        </Button>
        <BotonEnviar enviando={isSubmitting} tamano="md" className="">
          {inicial ? "Guardar dirección" : "Agregar dirección"}
        </BotonEnviar>
      </div>
    </form>
  );
}
