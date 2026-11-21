"use client";

import { useFieldArray, useFormContext } from "react-hook-form";

import { IconoAlerta, IconoFlechaAbajo, IconoFlechaArriba, IconoMas, IconoPapelera } from "@/components/ui/Iconos";
import type { DatosFormularioProducto } from "@/lib/validacion/producto";

import { SeccionFormulario } from "./Campos";

const claseCelda =
  "min-h-10 w-full rounded-sm border border-tinta-suave bg-crema px-3 text-base placeholder:text-tinta-suave disabled:cursor-not-allowed disabled:opacity-60 aria-invalid:border-peligro sm:text-sm";
const claseBotonIcono =
  "inline-flex size-9 items-center justify-center rounded-sm text-marino-oscuro transition-colors duration-150 hover:bg-crema disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:bg-transparent";

let contador = 0;
export function nuevaClave() {
  contador += 1;
  return `nueva-${contador}`;
}

export function varianteVacia(nombre = "") {
  return {
    id: null,
    clave: nuevaClave(),
    nombre,
    sku: "",
    precio: "",
    precio_anterior: "",
    alto_cm: "",
    ancho_cm: "",
    activa: true,
  };
}

const ENCABEZADOS = ["Nombre", "SKU", "Precio (S/)", "Precio anterior (S/)", "Medidas (cm)", "Activa", "Orden"];

export function SeccionTamanos({ soloLectura }: { soloLectura: boolean }) {
  const {
    control,
    register,
    watch,
    formState: { errors },
  } = useFormContext<DatosFormularioProducto>();
  const { fields, append, move, remove } = useFieldArray({ control, name: "variantes", keyName: "_key" });
  const errorGeneral = errors.variantes?.root?.message ?? errors.variantes?.message;

  return (
    <SeccionFormulario
      numero="02"
      titulo="Tamaños y precios"
      accion={
        !soloLectura && (
          <button
            type="button"
            onClick={() => append(varianteVacia(fields.length ? "" : "Único"), { shouldFocus: true })}
            className="inline-flex min-h-10 items-center gap-2 rounded-sm bg-dorado-suave/50 px-4 text-sm font-semibold text-dorado-oscuro transition-colors duration-150 hover:bg-dorado-suave"
          >
            <IconoMas tamano={16} />
            Agregar tamaño
          </button>
        )
      }
    >
      {errorGeneral && (
        <p role="alert" className="mb-5 flex gap-2 rounded-sm bg-peligro-suave p-3 text-sm text-pretty text-peligro">
          <IconoAlerta tamano={18} className="mt-px shrink-0" />
          {errorGeneral}
        </p>
      )}

      {fields.length === 0 ? (
        <p className="rounded-md bg-crema p-5 text-pretty text-tinta">
          Aún no tiene tamaños. Agrega uno: si el producto no tiene medidas distintas, llámalo «Único».
        </p>
      ) : (
        <div className="relative -mx-2 overflow-x-auto overscroll-x-contain px-2">
          {/* relative: las etiquetas sr-only (absolutas) quedan dentro del scroll */}
          <table className="w-full min-w-[56rem] border-separate border-spacing-x-3 border-spacing-y-2">
            <caption className="sr-only">Tamaños, precios y medidas del producto</caption>
            <thead>
              <tr>
                {ENCABEZADOS.map((texto) => (
                  <th
                    key={texto}
                    scope="col"
                    className="pb-1 text-start text-xs font-semibold tracking-[0.12em] whitespace-nowrap text-marino-oscuro uppercase"
                  >
                    {texto}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {fields.map((campo, indice) => {
                const nombre = watch(`variantes.${indice}.nombre`) || `tamaño ${indice + 1}`;
                const err = errors.variantes?.[indice];
                const celda = (
                  clave: "nombre" | "sku" | "precio" | "precio_anterior",
                  etiqueta: string,
                  extra: { placeholder?: string; inputMode?: "decimal"; className?: string } = {},
                ) => (
                  <td className="align-top">
                    <label className="sr-only" htmlFor={`${campo._key}-${clave}`}>
                      {etiqueta} de {nombre}
                    </label>
                    <input
                      id={`${campo._key}-${clave}`}
                      aria-invalid={err?.[clave] ? true : undefined}
                      aria-describedby={err?.[clave] ? `${campo._key}-${clave}-error` : undefined}
                      placeholder={extra.placeholder}
                      inputMode={extra.inputMode}
                      autoComplete="off"
                      className={`${claseCelda} ${extra.className ?? "text-tinta"}`}
                      {...register(`variantes.${indice}.${clave}`)}
                    />
                    {err?.[clave] && (
                      <p id={`${campo._key}-${clave}-error`} className="mt-1 text-xs text-pretty text-peligro">
                        {err[clave]?.message}
                      </p>
                    )}
                  </td>
                );
                return (
                  <tr key={campo._key}>
                    {celda("nombre", "Nombre", { placeholder: "Nro 0", className: "min-w-28 text-tinta" })}
                    {celda("sku", "SKU", { placeholder: "Automático", className: "min-w-48 text-tinta uppercase placeholder:normal-case" })}
                    {celda("precio", "Precio", {
                      placeholder: "0.00",
                      inputMode: "decimal",
                      className: "min-w-28 text-lg font-semibold text-dorado-oscuro tabular-nums sm:text-base",
                    })}
                    {celda("precio_anterior", "Precio anterior", {
                      placeholder: "Sin descuento",
                      inputMode: "decimal",
                      className: "min-w-28 text-tinta tabular-nums",
                    })}
                    <td className="align-top">
                      <div className="flex items-center gap-1.5">
                        {(["alto_cm", "ancho_cm"] as const).map((medida, posicion) => (
                          <span key={medida} className="contents">
                            {posicion === 1 && <span aria-hidden className="text-tinta">×</span>}
                            <label className="sr-only" htmlFor={`${campo._key}-${medida}`}>
                              {medida === "alto_cm" ? "Alto" : "Ancho"} en cm de {nombre}
                            </label>
                            <input
                              id={`${campo._key}-${medida}`}
                              inputMode="decimal"
                              placeholder={medida === "alto_cm" ? "Alto" : "Ancho"}
                              aria-invalid={err?.[medida] ? true : undefined}
                              className={`${claseCelda} w-20 text-tinta tabular-nums`}
                              {...register(`variantes.${indice}.${medida}`)}
                            />
                          </span>
                        ))}
                      </div>
                      {(err?.alto_cm || err?.ancho_cm) && (
                        <p className="mt-1 text-xs text-pretty text-peligro">
                          {(err.alto_cm ?? err.ancho_cm)?.message}
                        </p>
                      )}
                    </td>
                    <td className="pt-2.5 align-top">
                      <input
                        type="checkbox"
                        aria-label={`${nombre} activa`}
                        className="size-5 accent-marino-oscuro"
                        {...register(`variantes.${indice}.activa`)}
                      />
                    </td>
                    <td className="align-top whitespace-nowrap">
                      {!soloLectura && (
                        <>
                          <button
                            type="button"
                            aria-label={`Subir ${nombre}`}
                            disabled={indice === 0}
                            onClick={() => move(indice, indice - 1)}
                            className={claseBotonIcono}
                          >
                            <IconoFlechaArriba tamano={16} />
                          </button>
                          <button
                            type="button"
                            aria-label={`Bajar ${nombre}`}
                            disabled={indice === fields.length - 1}
                            onClick={() => move(indice, indice + 1)}
                            className={claseBotonIcono}
                          >
                            <IconoFlechaAbajo tamano={16} />
                          </button>
                          {/* Los tamaños guardados no se borran: se desactivan */}
                          {campo.id === null && (
                            <button
                              type="button"
                              aria-label={`Quitar ${nombre}`}
                              onClick={() => remove(indice)}
                              className={`${claseBotonIcono} text-peligro`}
                            >
                              <IconoPapelera tamano={16} />
                            </button>
                          )}
                        </>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      {!soloLectura && fields.length > 0 && (
        <p className="mt-4 text-sm text-pretty text-tinta">
          Si dejas el SKU vacío, se genera solo. Los tamaños guardados no se borran: desactívalos para que dejen
          de venderse.
        </p>
      )}
    </SeccionFormulario>
  );
}
