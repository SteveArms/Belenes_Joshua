"use client";

import Image from "next/image";
import { useId, useState, type DragEvent } from "react";

import { IconoPapelera, IconoSubir } from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";

import { SeccionFormulario } from "./Campos";
import { rechazoArchivo, TIPOS_IMAGEN, type ImagenFormulario } from "./imagenes";

interface PropsSeccionImagen {
  imagen: ImagenFormulario | null;
  /** Hay una imagen guardada debajo de la que se está eligiendo. */
  hayGuardada: boolean;
  soloLectura: boolean;
  alElegir: (archivo: File) => void;
  alCambiarTexto: (texto: string) => void;
  alQuitar: () => void;
}

const claseAccion =
  "inline-flex min-h-10 cursor-pointer items-center gap-2 rounded-sm px-3 text-sm font-semibold transition-colors duration-150";

export function SeccionImagen({
  imagen,
  hayGuardada,
  soloLectura,
  alElegir,
  alCambiarTexto,
  alQuitar,
}: PropsSeccionImagen) {
  const idEntrada = useId();
  const idTexto = `${idEntrada}-texto`;
  const [encima, setEncima] = useState(false);
  const [aviso, setAviso] = useState<{ texto: string; error: boolean } | null>(null);

  function recibir(lista: FileList | null) {
    const archivos = Array.from(lista ?? []);
    const [archivo] = archivos;
    if (!archivo) return;
    const rechazo = rechazoArchivo(archivo);
    if (rechazo) {
      setAviso({ texto: rechazo, error: true });
      return;
    }
    setAviso(
      archivos.length > 1
        ? { texto: `Cada producto lleva una sola imagen; se usó «${archivo.name}».`, error: false }
        : null,
    );
    alElegir(archivo);
  }

  function alSoltar(evento: DragEvent) {
    evento.preventDefault();
    setEncima(false);
    if (!soloLectura) recibir(evento.dataTransfer.files);
  }

  const entrada = (
    <input
      id={idEntrada}
      type="file"
      accept={TIPOS_IMAGEN.join(",")}
      className="sr-only"
      disabled={soloLectura}
      onChange={(evento) => {
        recibir(evento.target.files);
        evento.target.value = "";
      }}
    />
  );

  const eventosArrastre = {
    onDragOver: (evento: DragEvent) => {
      if (soloLectura) return;
      evento.preventDefault();
      setEncima(true);
    },
    onDragLeave: () => setEncima(false),
    onDrop: alSoltar,
  };

  const textoQuitar = imagen?.archivo && hayGuardada ? "Descartar cambio" : "Quitar imagen";

  return (
    <SeccionFormulario numero="03" titulo="Imagen" nota="Una por producto · PNG, JPG o WEBP hasta 5 MB">
      {!imagen ? (
        soloLectura ? (
          <p className="rounded-md bg-crema p-5 text-tinta">Este producto aún no tiene imagen.</p>
        ) : (
          <label
            htmlFor={idEntrada}
            {...eventosArrastre}
            className={`flex cursor-pointer flex-col items-center gap-3 rounded-md border-2 border-dashed px-6 py-10 text-center transition-colors duration-150 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-marino ${
              encima ? "border-dorado-oscuro bg-dorado-suave/30" : "border-dorado bg-crema hover:bg-linea/40"
            }`}
          >
            <span className="inline-flex size-11 items-center justify-center rounded-md bg-blanco text-dorado-oscuro shadow-tarjeta">
              <IconoSubir tamano={22} />
            </span>
            <span className="text-lg font-medium text-marino-oscuro">Arrastra y suelta la fotografía aquí</span>
            <span className="text-sm text-tinta">O haz clic para elegir un archivo · PNG, JPG o WEBP hasta 5 MB</span>
            {entrada}
          </label>
        )
      ) : (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-[minmax(0,16rem)_minmax(0,1fr)] sm:items-start">
          <div
            {...eventosArrastre}
            className={`relative aspect-square overflow-hidden rounded-md bg-crema ${
              encima ? "outline-2 outline-offset-2 outline-dorado-oscuro" : ""
            }`}
          >
            {imagen.archivo ? (
              <Image src={imagen.url} alt="" fill unoptimized className="object-cover" />
            ) : (
              <ImagenCloudinary
                src={imagen.url}
                alt=""
                fill
                sizes="(min-width: 40rem) 16rem, 90vw"
                className="object-cover outline -outline-offset-1 outline-black/10"
              />
            )}
            {imagen.archivo && imagen.progreso === null && (
              <span className="absolute end-2 top-2 rounded-sm bg-blanco px-2 py-1 text-xs font-semibold text-marino-oscuro">
                Sin guardar
              </span>
            )}
            {imagen.progreso !== null && (
              <div className="absolute inset-x-0 bottom-0 bg-blanco/90 px-3 py-2">
                <div
                  role="progressbar"
                  aria-label="Subiendo la imagen"
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-valuenow={Math.round(imagen.progreso * 100)}
                  className="h-1.5 overflow-hidden rounded-full bg-linea"
                >
                  <div
                    className="h-full bg-marino-oscuro motion-safe:transition-[width] motion-safe:duration-150"
                    style={{ width: `${Math.round(imagen.progreso * 100)}%` }}
                  />
                </div>
              </div>
            )}
          </div>

          <div className="flex flex-col gap-5">
            <div className="flex flex-col gap-1.5">
              <label htmlFor={idTexto} className="text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase">
                Texto alternativo
              </label>
              <input
                id={idTexto}
                value={imagen.texto}
                onChange={(evento) => alCambiarTexto(evento.target.value)}
                maxLength={255}
                placeholder="Portal de madera con la Sagrada Familia"
                aria-invalid={imagen.error ? true : undefined}
                aria-describedby={`${idTexto}-ayuda${imagen.error ? ` ${idTexto}-error` : ""}`}
                disabled={soloLectura}
                className="min-h-10 w-full rounded-sm border border-tinta-suave bg-crema px-3 text-base text-tinta placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 aria-invalid:border-peligro sm:text-sm"
              />
              <p id={`${idTexto}-ayuda`} className="text-xs text-pretty text-tinta">
                Describe la foto para quien usa lector de pantalla.
              </p>
              {imagen.error && (
                <p id={`${idTexto}-error`} className="text-xs text-pretty text-peligro">
                  {imagen.error}
                </p>
              )}
            </div>

            {!soloLectura && (
              <div className="flex flex-wrap items-center gap-2">
                <label
                  htmlFor={idEntrada}
                  className={`${claseAccion} border border-tinta-suave text-marino-oscuro hover:bg-crema has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-marino`}
                >
                  <IconoSubir tamano={16} />
                  Reemplazar imagen
                  {entrada}
                </label>
                <button type="button" onClick={alQuitar} className={`${claseAccion} text-peligro hover:bg-peligro-suave`}>
                  <IconoPapelera tamano={16} />
                  {textoQuitar}
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      <div role="status">
        {aviso && (
          <p
            className={`mt-3 rounded-sm p-3 text-sm text-pretty ${
              aviso.error ? "bg-peligro-suave text-peligro" : "bg-dorado-suave/40 text-dorado-oscuro"
            }`}
          >
            {aviso.texto}
          </p>
        )}
      </div>
    </SeccionFormulario>
  );
}
