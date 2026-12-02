"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { CircleCheck, Mail, MessageSquareText, Phone, Send, Tag, User } from "lucide-react";
import { useEffect, useState } from "react";
import { useForm, useWatch } from "react-hook-form";

import { useAuth } from "@/components/auth/AuthProvider";
import {
  AlertaFormulario,
  alEnviarSinRepetir,
  aplicarErroresApi,
  BotonEnviar,
} from "@/components/auth/formulario";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { Textarea } from "@/components/ui/Textarea";
import { contacto } from "@/lib/api";
import {
  ASUNTOS,
  esquemaContacto,
  MAX_MENSAJE,
  type DatosFormularioContacto,
  type EntradaFormularioContacto,
} from "@/lib/validacion/contacto";
import type { Usuario } from "@/types/usuario";

const CAMPOS = ["nombre", "email", "telefono", "asunto", "mensaje"] as const;

function valoresIniciales(usuario: Usuario | null): EntradaFormularioContacto {
  return {
    nombre: usuario ? `${usuario.first_name} ${usuario.last_name}`.trim() : "",
    email: usuario?.email ?? "",
    telefono: usuario?.telefono ?? "",
    asunto: "",
    mensaje: "",
    sitio_web: "",
  };
}

export function FormularioContacto({ enlaceWhatsapp }: { enlaceWhatsapp: string | null }) {
  const { usuario } = useAuth();
  const [enviado, setEnviado] = useState(false);
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setError,
    reset,
    control,
    formState: { errors, isSubmitting },
  } = useForm<EntradaFormularioContacto, unknown, DatosFormularioContacto>({
    resolver: zodResolver(esquemaContacto),
    defaultValues: valoresIniciales(null),
  });
  const mensaje = useWatch({ control, name: "mensaje" }) ?? "";

  // Completa los datos de la sesión sin pisar lo que la persona ya escribió.
  useEffect(() => {
    if (usuario) reset(valoresIniciales(usuario), { keepDirtyValues: true });
  }, [usuario, reset]);

  async function enviar(datos: DatosFormularioContacto) {
    setErrorGeneral(null);
    setEnviado(false);
    try {
      await contacto.enviarMensaje(datos);
      reset(valoresIniciales(usuario));
      setEnviado(true);
    } catch (error) {
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS));
    }
  }

  return (
    <form noValidate onSubmit={alEnviarSinRepetir(isSubmitting, handleSubmit(enviar))}>
      <div className="flex items-center gap-4 rounded-md bg-crema p-4">
        <span className="flex size-11 shrink-0 items-center justify-center rounded-sm bg-marino text-blanco">
          <MessageSquareText aria-hidden size={20} strokeWidth={1.75} />
        </span>
        <div>
          <p className="text-xs font-semibold tracking-[0.16em] text-dorado-oscuro uppercase">
            Formulario de contacto
          </p>
          <h2 className="mt-0.5 font-serif text-xl leading-snug font-bold text-marino-oscuro">
            Envíanos tu consulta
          </h2>
        </div>
      </div>

      <div role="status" className="mt-6 empty:mt-0">
        {enviado && (
          <p className="flex gap-2.5 rounded-md bg-olivo-suave p-4 text-sm text-pretty text-olivo-oscuro">
            <CircleCheck aria-hidden size={18} strokeWidth={2} className="mt-px shrink-0" />
            <span>
              ¡Gracias! Te responderemos pronto. Si es urgente,{" "}
              {enlaceWhatsapp ? (
                <a
                  href={enlaceWhatsapp}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="font-semibold underline underline-offset-4"
                >
                  escríbenos por WhatsApp
                  <span className="sr-only"> (se abre en otra pestaña)</span>
                </a>
              ) : (
                "escríbenos por WhatsApp"
              )}
              .
            </span>
          </p>
        )}
      </div>

      <div className="mt-6 grid gap-5 sm:grid-cols-2">
        <Input
          etiqueta="Nombre completo"
          etiquetaMayusculas
          obligatorio
          autoComplete="name"
          placeholder="Ana Quispe"
          icono={<User aria-hidden size={16} strokeWidth={1.75} />}
          error={errors.nombre?.message}
          {...register("nombre")}
        />
        <Input
          etiqueta="Correo electrónico"
          etiquetaMayusculas
          obligatorio
          type="email"
          autoComplete="email"
          spellCheck={false}
          placeholder="nombre@ejemplo.com"
          icono={<Mail aria-hidden size={16} strokeWidth={1.75} />}
          error={errors.email?.message}
          {...register("email")}
        />
        <Input
          etiqueta="Teléfono o WhatsApp"
          etiquetaMayusculas
          type="tel"
          autoComplete="tel"
          placeholder="987 654 321"
          icono={<Phone aria-hidden size={16} strokeWidth={1.75} />}
          accionEtiqueta={<span className="text-xs text-tinta">Opcional</span>}
          error={errors.telefono?.message}
          {...register("telefono")}
        />
        <Select
          etiqueta="Motivo de consulta"
          etiquetaMayusculas
          obligatorio
          icono={<Tag aria-hidden size={16} strokeWidth={1.75} />}
          error={errors.asunto?.message}
          {...register("asunto")}
        >
          <option value="" disabled>
            Elige un motivo
          </option>
          {ASUNTOS.map((asunto) => (
            <option key={asunto.valor} value={asunto.valor}>
              {asunto.etiqueta}
            </option>
          ))}
        </Select>
        <Textarea
          etiqueta="Mensaje"
          etiquetaMayusculas
          obligatorio
          rows={5}
          placeholder="Cuéntanos qué pesebre o complemento buscas, la medida de tus figuras o el código de tu pedido."
          maxCaracteres={MAX_MENSAJE}
          longitud={mensaje.length}
          error={errors.mensaje?.message}
          classNameContenedor="sm:col-span-2"
          {...register("mensaje")}
        />
      </div>

      {/* Campo trampa: invisible para personas, los bots lo rellenan. */}
      <div aria-hidden inert className="absolute -start-[10000px] top-auto size-px overflow-hidden">
        <label htmlFor="contacto-sitio-web">Sitio web</label>
        <input
          id="contacto-sitio-web"
          type="text"
          tabIndex={-1}
          autoComplete="off"
          {...register("sitio_web")}
        />
      </div>

      <div className="has-[p]:mt-5">
        <AlertaFormulario mensaje={errorGeneral} />
      </div>

      <div className="mt-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <BotonEnviar enviando={isSubmitting} className="w-full sm:w-auto">
          {!isSubmitting && <Send aria-hidden size={16} strokeWidth={1.75} />}
          Enviar mensaje
        </BotonEnviar>
        <p className="text-sm text-tinta">
          Los campos con <span className="text-peligro">*</span> son obligatorios.
        </p>
      </div>
    </form>
  );
}
