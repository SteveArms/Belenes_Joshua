"use client";

import Image from "next/image";
import { useId, useState, type DragEvent } from "react";

import {
  IconoChevronDerecha,
  IconoChevronIzquierda,
  IconoPapelera,
  IconoSubir,
} from "@/components/ui/Iconos";
import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";

import { SeccionFormulario } from "./Campos";
import { rechazoArchivo, TIPOS_IMAGEN, type ImagenFormulario } from "./imagenes";

interface PropsSeccionImagenes {
  imagenes: ImagenFormulario[];
  principal: string | null;
  soloLectura: boolean;
  alAgregar: (archivos: File[]) => void;
  alCambiarTexto: (clave: string, texto: string) => void;
  alMover: (clave: string, hacia: number) => void;
  alMarcarPrincipal: (clave: string) => void;
  alEliminar: (imagen: ImagenFormulario) => void;
}

const claseBoton =
  "inline-flex size-9 items-center justify-center rounded-sm text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:bg-transparent";

export function SeccionImagenes({
  imagenes,
  principal,
  soloLectura,
  alAgregar,
  alCambiarTexto,
  alMover,
  alMarcarPrincipal,
  alEliminar,
}: PropsSeccionImagenes) {
  const idEntrada = useId();
  const [encima, setEncima] = useState(false);
  const [rechazos, setRechazos] = useState<string[]>([]);
  const [arrastrada, setArrastrada] = useState<string | null>(null);

  function recibir(lista: FileList | null) {
    const archivos = Array.from(lista ?? []);
    setRechazos(archivos.map(rechazoArchivo).filter((motivo): motivo is string => motivo !== null));
    const validos = archivos.filter((archivo) => rechazoArchivo(archivo) === null);
    if (validos.length) alAgregar(validos);
  }

  function alSoltarArchivos(evento: DragEvent) {
    evento.preventDefault();
    setEncima(false);
    if (evento.dataTransfer.files.length) recibir(evento.dataTransfer.files);
  }

  function alSoltarSobre(evento: DragEvent, destino: number) {
    evento.preventDefault();
    if (arrastrada) alMover(arrastrada, destino);
    setArrastrada(null);
  }

  return (
    <SeccionFormulario
      numero="03"
      titulo="Imágenes"
      nota={imagenes.length > 1 && !soloLectura ? "Arrastra para reordenar" : undefined}
    >
      {!soloLectura && (
        <>
          <label
            htmlFor={idEntrada}
            onDragOver={(evento) => {
              evento.preventDefault();
              setEncima(true);
            }}
            onDragLeave={() => setEncima(false)}
            onDrop={alSoltarArchivos}
            className={`flex cursor-pointer flex-col items-center gap-3 rounded-md border-2 border-dashed px-6 py-10 text-center transition-colors duration-150 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-marino ${
              encima ? "border-dorado-oscuro bg-dorado-suave/30" : "border-dorado bg-crema hover:bg-linea/40"
            }`}
          >
            <span className="inline-flex size-11 items-center justify-center rounded-md bg-blanco text-dorado-oscuro shadow-tarjeta">
              <IconoSubir tamano={22} />
            </span>
            <span className="text-lg font-medium text-marino-oscuro">Arrastra y suelta tus fotografías aquí</span>
            <span className="text-sm text-tinta">
              O haz clic para seleccionar archivos · PNG, JPG o WEBP hasta 5 MB
            </span>
            <input
              id={idEntrada}
              type="file"
              multiple
              accept={TIPOS_IMAGEN.join(",")}
              className="sr-only"
              onChange={(evento) => {
                recibir(evento.target.files);
                evento.target.value = "";
              }}
            />
          </label>
          <div role="alert">
            {rechazos.length > 0 && (
              <ul className="mt-3 flex flex-col gap-1 rounded-sm bg-peligro-suave p-3 text-sm text-peligro">
                {rechazos.map((motivo) => (
                  <li key={motivo}>{motivo}</li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}

      {imagenes.length === 0 ? (
        soloLectura && <p className="rounded-md bg-crema p-5 text-tinta">Este producto aún no tiene imágenes.</p>
      ) : (
        <ul className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {imagenes.map((imagen, indice) => {
            const esPrincipal = imagen.clave === principal;
            const idTexto = `${idEntrada}-${imagen.clave}`;
            const nombre = imagen.texto.trim() || `imagen ${indice + 1}`;
            return (
              <li
                key={imagen.clave}
                draggable={!soloLectura}
                onDragStart={() => setArrastrada(imagen.clave)}
                onDragEnd={() => setArrastrada(null)}
                onDragOver={(evento) => arrastrada && evento.preventDefault()}
                onDrop={(evento) => alSoltarSobre(evento, indice)}
                className={`flex flex-col gap-3 ${arrastrada === imagen.clave ? "opacity-50" : ""}`}
              >
                <div className="relative aspect-square overflow-hidden rounded-md bg-crema">
                  {imagen.archivo ? (
                    <Image src={imagen.url} alt="" fill unoptimized className="object-cover" />
                  ) : (
                    <ImagenCloudinary
                      src={imagen.url}
                      alt=""
                      fill
                      sizes="(min-width: 80rem) 14rem, (min-width: 40rem) 45vw, 90vw"
                      className="object-cover outline -outline-offset-1 outline-black/10"
                    />
                  )}
                  {esPrincipal && (
                    <span className="absolute start-2 top-2 rounded-sm bg-dorado-oscuro px-2 py-1 text-xs font-semibold tracking-[0.1em] text-blanco uppercase">
                      ✦ Principal
                    </span>
                  )}
                  {imagen.id === null && imagen.progreso === null && (
                    <span className="absolute end-2 top-2 rounded-sm bg-blanco px-2 py-1 text-xs font-semibold text-marino-oscuro">
                      Sin guardar
                    </span>
                  )}
                  {imagen.progreso !== null && (
                    <div className="absolute inset-x-0 bottom-0 bg-blanco/90 px-3 py-2">
                      <div
                        role="progressbar"
                        aria-label={`Subiendo ${nombre}`}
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

                <div className="flex flex-col gap-1.5">
                  <label htmlFor={idTexto} className="text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase">
                    Texto alternativo
                  </label>
                  <input
                    id={idTexto}
                    value={imagen.texto}
                    onChange={(evento) => alCambiarTexto(imagen.clave, evento.target.value)}
                    maxLength={255}
                    placeholder="Portal de madera con la Sagrada Familia"
                    aria-invalid={imagen.error ? true : undefined}
                    aria-describedby={imagen.error ? `${idTexto}-error` : undefined}
                    disabled={soloLectura}
                    className="min-h-10 w-full rounded-sm border border-tinta-suave bg-crema px-3 text-base text-tinta placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 aria-invalid:border-peligro sm:text-sm"
                  />
                  {imagen.error && (
                    <p id={`${idTexto}-error`} className="text-xs text-pretty text-peligro">
                      {imagen.error}
                    </p>
                  )}
                </div>

                {!soloLectura && (
                  <div className="flex flex-wrap items-center gap-1">
                    <button
                      type="button"
                      aria-label={`Mover ${nombre} antes`}
                      disabled={indice === 0}
                      onClick={() => alMover(imagen.clave, indice - 1)}
                      className={claseBoton}
                    >
                      <IconoChevronIzquierda tamano={16} className="rtl:-scale-x-100" />
                    </button>
                    <button
                      type="button"
                      aria-label={`Mover ${nombre} después`}
                      disabled={indice === imagenes.length - 1}
                      onClick={() => alMover(imagen.clave, indice + 1)}
                      className={claseBoton}
                    >
                      <IconoChevronDerecha tamano={16} className="rtl:-scale-x-100" />
                    </button>
                    {!esPrincipal && (
                      <button
                        type="button"
                        onClick={() => alMarcarPrincipal(imagen.clave)}
                        className="inline-flex min-h-9 items-center rounded-sm px-2 text-sm font-semibold text-dorado-oscuro transition-colors duration-150 hover:bg-crema"
                      >
                        Marcar principal
                      </button>
                    )}
                    <button
                      type="button"
                      aria-label={`Eliminar ${nombre}`}
                      onClick={() => alEliminar(imagen)}
                      className={`${claseBoton} ms-auto text-peligro`}
                    >
                      <IconoPapelera tamano={16} />
                    </button>
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </SeccionFormulario>
  );
}
