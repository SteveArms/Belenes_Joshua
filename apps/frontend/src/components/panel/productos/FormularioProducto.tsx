"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Controller, FormProvider, useForm, useWatch, type FieldPath } from "react-hook-form";
import type { z } from "zod";

import { Button, clasesBoton } from "@/components/ui/Button";
import { IconoAlerta, IconoCargando, IconoCheckCirculo, IconoTienda } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { catalogo as api } from "@/lib/api/panel";
import { mensajeDeError } from "@/lib/panel/formato";
import { useAvisoSalida } from "@/lib/panel/useAvisoSalida";
import {
  esquemaProducto,
  generarSlug,
  type DatosFormularioProducto,
} from "@/lib/validacion/producto";
import type { CategoriaPanel, ProductoPanel } from "@/types/panel";

import { EncabezadoPagina } from "../EncabezadoPagina";
import { Interruptor } from "../Interruptor";
import { ModalConfirmacion } from "../ModalConfirmacion";
import { CampoArea, CampoSelect, SeccionFormulario } from "./Campos";
import { aplanarCategorias } from "./comun";
import {
  aplanarErrores,
  productoAApi,
  valoresDesde,
  varianteAApi,
  varianteCambio,
} from "./guardado";
import { desdeApi, hayCambiosEnImagenes, type ImagenFormulario } from "./imagenes";
import { ModalCategoria } from "./ModalCategoria";
import { SeccionImagenes } from "./SeccionImagenes";
import { SeccionTamanos, varianteVacia } from "./SeccionTamanos";

type Salida = z.output<typeof esquemaProducto>;

const CAMPOS_PRODUCTO = [
  "nombre",
  "slug",
  "categoria_id",
  "descripcion_corta",
  "descripcion",
  "disponible_desde",
  "disponible_hasta",
] as const;
const CAMPOS_VARIANTE = ["nombre", "sku", "precio", "precio_anterior", "alto_cm", "ancho_cm"];
const SIN_TEXTO_ALTERNATIVO = "Describe la imagen para quien no puede verla, p. ej. «Portal de madera con la Sagrada Familia».";

/** Error de un paso del guardado, con el prefijo de los campos a los que se refiere. */
class FalloPaso extends Error {
  constructor(
    readonly prefijo: string,
    readonly causa: unknown,
  ) {
    super("Falló un paso del guardado.");
  }
}

async function paso<T>(prefijo: string, accion: () => Promise<T>): Promise<T> {
  try {
    return await accion();
  } catch (error) {
    throw new FalloPaso(prefijo, error);
  }
}

function principalDe(producto: ProductoPanel | null) {
  const imagen = producto?.imagenes.find((i) => i.es_principal);
  return imagen ? `img-${imagen.id}` : null;
}

interface PropsFormularioProducto {
  producto: ProductoPanel | null;
  categorias: CategoriaPanel[];
  alCrearCategoria: () => void;
  soloLectura: boolean;
}

export function FormularioProducto({ producto, categorias, alCrearCategoria, soloLectura }: PropsFormularioProducto) {
  const toast = useToast();
  const [guardado, setGuardado] = useState<ProductoPanel | null>(producto);
  const [imagenes, setImagenes] = useState<ImagenFormulario[]>(() => desdeApi(producto?.imagenes ?? []));
  const [principal, setPrincipal] = useState<string | null>(() => principalDe(producto));
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);
  const [guardando, setGuardando] = useState(false);
  const [modalCategoria, setModalCategoria] = useState(false);
  const [porEliminar, setPorEliminar] = useState<ImagenFormulario | null>(null);
  const [eliminando, setEliminando] = useState(false);
  // En un producto nuevo el slug sigue al nombre hasta que alguien lo edita.
  const [slugManual, setSlugManual] = useState(Boolean(producto));

  const metodos = useForm<DatosFormularioProducto, unknown, Salida>({
    resolver: zodResolver(esquemaProducto),
    defaultValues: valoresDesde(producto, varianteVacia("Único")),
  });
  const {
    register,
    control,
    handleSubmit,
    reset,
    setError,
    setValue,
    formState: { errors, isDirty },
  } = metodos;
  const slug = useWatch({ control, name: "slug" });

  const hayCambios = !soloLectura && (isDirty || hayCambiosEnImagenes(imagenes, principal, guardado?.imagenes ?? []));
  const aviso = useAvisoSalida(hayCambios && !guardando);

  // Libera las vistas previas locales al salir.
  const imagenesActuales = useRef(imagenes);
  useEffect(() => {
    imagenesActuales.current = imagenes;
  }, [imagenes]);
  useEffect(
    () => () => imagenesActuales.current.forEach((i) => i.archivo && URL.revokeObjectURL(i.url)),
    [],
  );

  function actualizarImagen(clave: string, cambios: Partial<ImagenFormulario>) {
    setImagenes((lista) => lista.map((i) => (i.clave === clave ? { ...i, ...cambios } : i)));
  }

  function agregarImagenes(archivos: File[]) {
    const nuevas = archivos.map((archivo, indice) => ({
      clave: `nueva-${Date.now()}-${indice}`,
      id: null,
      url: URL.createObjectURL(archivo),
      archivo,
      texto: "",
      textoGuardado: "",
      progreso: null,
      error: null,
    }));
    setImagenes((lista) => [...lista, ...nuevas]);
    setPrincipal((actual) => actual ?? nuevas[0]?.clave ?? null);
  }

  function moverImagen(clave: string, destino: number) {
    setImagenes((lista) => {
      const origen = lista.findIndex((i) => i.clave === clave);
      if (origen < 0 || destino < 0 || destino >= lista.length) return lista;
      const copia = [...lista];
      const [movida] = copia.splice(origen, 1);
      copia.splice(destino, 0, movida);
      return copia;
    });
  }

  function quitarLocal(imagen: ImagenFormulario) {
    URL.revokeObjectURL(imagen.url);
    const restantes = imagenes.filter((i) => i.clave !== imagen.clave);
    setImagenes(restantes);
    if (principal === imagen.clave) setPrincipal(restantes[0]?.clave ?? null);
  }

  async function eliminarGuardada() {
    if (!porEliminar?.id || !guardado) return;
    setEliminando(true);
    try {
      const actualizado = await api.eliminarImagen(guardado.id, porEliminar.id);
      setGuardado(actualizado);
      setImagenes((lista) => lista.filter((i) => i.clave !== porEliminar.clave));
      if (principal === porEliminar.clave) setPrincipal(principalDe(actualizado));
      toast.exito("Imagen eliminada.");
      setPorEliminar(null);
    } catch (error) {
      toast.error(mensajeDeError(error, "No se pudo eliminar la imagen."));
    } finally {
      setEliminando(false);
    }
  }

  async function guardarImagenes(producto: ProductoPanel) {
    let actual = producto;
    const idPorClave = new Map(imagenes.filter((i) => i.id !== null).map((i) => [i.clave, i.id as number]));

    for (const imagen of imagenes) {
      if (imagen.id !== null && imagen.texto.trim() !== imagen.textoGuardado) {
        actual = await paso(`imagen:${imagen.clave}`, () =>
          api.editarImagen(producto.id, imagen.id as number, { texto_alternativo: imagen.texto.trim() }),
        );
      }
    }
    for (const imagen of imagenes) {
      if (imagen.id !== null || !imagen.archivo) continue;
      const conocidas = new Set(actual.imagenes.map((i) => i.id));
      actualizarImagen(imagen.clave, { progreso: 0, error: null });
      actual = await paso(`imagen:${imagen.clave}`, () =>
        api.subirImagen(producto.id, imagen.archivo as File, imagen.texto.trim(), {
          esPrincipal: imagen.clave === principal,
          alProgreso: (fraccion) => actualizarImagen(imagen.clave, { progreso: fraccion }),
        }),
      );
      const nueva = actual.imagenes.find((i) => !conocidas.has(i.id));
      if (nueva) {
        idPorClave.set(imagen.clave, nueva.id);
        // Ya subida: si un paso posterior falla, no se vuelve a subir.
        actualizarImagen(imagen.clave, { id: nueva.id, textoGuardado: nueva.texto_alternativo, progreso: null });
      }
    }

    const idPrincipal = principal ? idPorClave.get(principal) : undefined;
    if (idPrincipal && !actual.imagenes.find((i) => i.id === idPrincipal)?.es_principal) {
      actual = await paso("imagenes", () => api.editarImagen(producto.id, idPrincipal, { es_principal: true }));
    }

    const orden = imagenes.map((i) => idPorClave.get(i.clave)).filter((id): id is number => id !== undefined);
    const ordenGuardado = desdeApi(actual.imagenes).map((i) => i.id);
    if (orden.length === ordenGuardado.length && orden.join() !== ordenGuardado.join()) {
      actual = await paso("imagenes", () => api.reordenarImagenes(producto.id, orden));
    }
    return actual;
  }

  async function guardarVariantes(producto: ProductoPanel, datos: Salida) {
    let actual = producto;
    const ids = datos.variantes.map((v) => v.id);

    for (const [indice, variante] of datos.variantes.entries()) {
      if (variante.id !== null) continue;
      const conocidas = new Set(actual.variantes.map((v) => v.id));
      actual = await paso(`variantes.${indice}.`, () => api.crearVariante(producto.id, varianteAApi(variante)));
      const nueva = actual.variantes.find((v) => !conocidas.has(v.id));
      if (nueva) {
        ids[indice] = nueva.id;
        // Ya creada: si un paso posterior falla, no se vuelve a crear.
        setValue(`variantes.${indice}.id`, nueva.id);
      }
    }
    for (const [indice, variante] of datos.variantes.entries()) {
      if (variante.id === null) continue;
      const original = actual.variantes.find((v) => v.id === variante.id);
      if (varianteCambio(variante, original)) {
        actual = await paso(`variantes.${indice}.`, () =>
          api.editarVariante(producto.id, variante.id as number, varianteAApi(variante)),
        );
      }
    }
    const orden = ids.filter((id): id is number => id !== null);
    const ordenGuardado = [...actual.variantes].sort((a, b) => a.orden - b.orden || a.id - b.id).map((v) => v.id);
    if (orden.length === ordenGuardado.length && orden.join() !== ordenGuardado.join()) {
      actual = await paso("variantes", () => api.reordenarVariantes(producto.id, orden));
    }
    return actual;
  }

  function mostrarError(error: unknown) {
    const prefijo = error instanceof FalloPaso ? error.prefijo : "";
    const causa = error instanceof FalloPaso ? error.causa : error;

    if (prefijo.startsWith("imagen:")) {
      actualizarImagen(prefijo.slice("imagen:".length), {
        progreso: null,
        error: mensajeDeError(causa, "No se pudo guardar esta imagen."),
      });
      setErrorGeneral("Algunas imágenes no se guardaron. Revisa los mensajes bajo cada una.");
      return;
    }
    if (!(causa instanceof ErrorApi)) {
      setErrorGeneral(mensajeDeError(causa, "No se pudieron guardar los cambios. Inténtalo de nuevo."));
      return;
    }
    if (causa.codigo === "sin_variante_activa") {
      setError("variantes", { type: "servidor", message: causa.detalle });
      return;
    }

    const sinCampo: string[] = [];
    let primero = true;
    for (const [campo, mensaje] of Object.entries(aplanarErrores(causa.campos))) {
      let ruta = `${prefijo}${campo}`;
      // El nombre repetido de un tamaño llega como error general de la fila.
      if (prefijo.startsWith("variantes.") && campo === "non_field_errors") ruta = `${prefijo}nombre`;
      if (!prefijo && campo === "non_field_errors") ruta = "disponible_hasta";
      const esCampo =
        (CAMPOS_PRODUCTO as readonly string[]).includes(ruta) ||
        /^variantes\.\d+\.(\w+)$/.test(ruta) && CAMPOS_VARIANTE.includes(ruta.split(".")[2]);
      if (esCampo) {
        setError(ruta as FieldPath<DatosFormularioProducto>, { type: "servidor", message: mensaje }, { shouldFocus: primero });
        primero = false;
      } else {
        sinCampo.push(mensaje);
      }
    }
    if (sinCampo.length || causa.codigo !== "datos_invalidos") {
      setErrorGeneral(sinCampo.join(" ") || causa.detalle);
    }
  }

  async function guardar(datos: Salida) {
    setErrorGeneral(null);
    const sinTexto = imagenes.filter((i) => !i.texto.trim());
    if (sinTexto.length) {
      setImagenes((lista) => lista.map((i) => (i.texto.trim() ? i : { ...i, error: SIN_TEXTO_ALTERNATIVO })));
      setErrorGeneral("Cada imagen necesita su texto alternativo.");
      return;
    }

    setGuardando(true);
    const esNuevo = guardado === null;
    let actual = guardado;
    try {
      const datosProducto = productoAApi(datos);
      if (!actual) {
        actual = await paso("", () =>
          api.crearProducto({ ...datosProducto, variantes: datos.variantes.map(varianteAApi) }),
        );
        setGuardado(actual);
        // Ya creado: cambia la URL sin recargar, para no perder las imágenes pendientes.
        window.history.replaceState(null, "", `/panel/productos/${actual.id}`);
      } else {
        const apagar = actual.activo && !datosProducto.activo;
        if (apagar) actual = await paso("", () => api.editarProducto((actual as ProductoPanel).id, datosProducto));
        actual = await guardarVariantes(actual, datos);
        if (!apagar) actual = await paso("", () => api.editarProducto((actual as ProductoPanel).id, datosProducto));
      }
      actual = await guardarImagenes(actual);

      imagenes.forEach((i) => i.archivo && URL.revokeObjectURL(i.url));
      setGuardado(actual);
      setImagenes(desdeApi(actual.imagenes));
      setPrincipal(principalDe(actual));
      reset(valoresDesde(actual, varianteVacia("Único")));
      setSlugManual(true);
      toast.exito(esNuevo ? `«${actual.nombre}» se creó.` : "Cambios guardados.");
    } catch (error) {
      if (actual) setGuardado(actual);
      mostrarError(error);
    } finally {
      setGuardando(false);
    }
  }

  const opcionesCategoria = aplanarCategorias(categorias);
  const nombreActual = guardado?.nombre;

  return (
    <div className="flex flex-col gap-8">
      <EncabezadoPagina
        etiqueta="Catálogo artesanal"
        titulo={nombreActual ?? "Nuevo producto"}
        acciones={
          <span className="inline-flex items-center gap-2 rounded-full bg-linea/60 px-4 py-1.5 text-sm text-marino-oscuro">
            <span aria-hidden className="size-2 rounded-full bg-marino-oscuro" />
            {soloLectura ? "Solo lectura" : nombreActual ? "Editando" : "Sin guardar"}
          </span>
        }
      />

      {soloLectura && (
        <p className="flex gap-3 rounded-md bg-dorado-suave/40 p-4 text-pretty text-dorado-oscuro">
          <IconoAlerta tamano={20} className="mt-0.5 shrink-0" />
          Tu rol puede ver los productos, pero no editarlos.
        </p>
      )}

      <FormProvider {...metodos}>
        <form noValidate onSubmit={handleSubmit(guardar)} className="flex flex-col gap-8">
          <fieldset disabled={soloLectura || guardando} className="contents">
            <SeccionFormulario numero="01" titulo="Datos generales" nota="Información principal de ficha">
              <div className="grid grid-cols-1 gap-6">
                <Input
                  etiqueta="Nombre del producto"
                  variante="relleno"
                  etiquetaMayusculas
                  maxLength={150}
                  error={errors.nombre?.message}
                  {...register("nombre", {
                    onChange: (evento) => {
                      if (!slugManual) setValue("slug", generarSlug(evento.target.value), { shouldDirty: true });
                    },
                  })}
                />
                <Input
                  etiqueta="Slug (dirección en la tienda)"
                  variante="relleno"
                  etiquetaMayusculas
                  maxLength={170}
                  spellCheck={false}
                  error={errors.slug?.message}
                  ayuda={`/productos/${slug || "…"} · Cambiarlo rompe los enlaces que ya se compartieron.`}
                  {...register("slug", { onChange: () => setSlugManual(true) })}
                />
                <CampoSelect
                  etiqueta="Categoría y subcategoría"
                  error={errors.categoria_id?.message}
                  accion={
                    !soloLectura && (
                      <button
                        type="button"
                        onClick={() => setModalCategoria(true)}
                        className="text-sm font-semibold text-dorado-oscuro underline-offset-4 hover:underline"
                      >
                        Nueva categoría
                      </button>
                    )
                  }
                  {...register("categoria_id")}
                >
                  <option value="">Elige una categoría</option>
                  {opcionesCategoria.map((opcion) => (
                    <option key={opcion.id} value={opcion.id}>
                      {opcion.etiqueta}
                      {opcion.activa ? "" : " (inactiva)"}
                    </option>
                  ))}
                </CampoSelect>
                <Input
                  etiqueta="Descripción corta"
                  variante="relleno"
                  etiquetaMayusculas
                  maxLength={200}
                  ayuda="Aparece en las tarjetas del catálogo."
                  error={errors.descripcion_corta?.message}
                  {...register("descripcion_corta")}
                />
                <CampoArea
                  etiqueta="Descripción amplia"
                  rows={4}
                  maxLength={5000}
                  error={errors.descripcion?.message}
                  {...register("descripcion")}
                />
                <fieldset className="grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2">
                  <legend className="mb-3 text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase">
                    Temporada
                  </legend>
                  <Input
                    type="date"
                    etiqueta="Disponible desde"
                    variante="relleno"
                    error={errors.disponible_desde?.message}
                    {...register("disponible_desde")}
                  />
                  <Input
                    type="date"
                    etiqueta="Disponible hasta"
                    variante="relleno"
                    ayuda="Déjalas vacías si se vende todo el año."
                    error={errors.disponible_hasta?.message}
                    {...register("disponible_hasta")}
                  />
                </fieldset>
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  {(
                    [
                      ["activo", "Producto activo", "Visible en el catálogo público", "marino"],
                      ["es_destacado", "Destacado en inicio", "Mostrar en la galería principal", "dorado"],
                    ] as const
                  ).map(([campo, titulo, descripcion, tono]) => (
                    <div key={campo} className="flex items-center justify-between gap-4 rounded-md bg-crema p-4">
                      <div>
                        <p id={`etiqueta-${campo}`} className="text-lg text-marino-oscuro">
                          {titulo}
                        </p>
                        <p id={`ayuda-${campo}`} className="text-sm text-tinta">
                          {descripcion}
                        </p>
                      </div>
                      <Controller
                        control={control}
                        name={campo}
                        render={({ field }) => (
                          <Interruptor
                            activo={field.value}
                            alCambiar={field.onChange}
                            tono={tono}
                            disabled={soloLectura || guardando}
                            aria-labelledby={`etiqueta-${campo}`}
                            aria-describedby={`ayuda-${campo}`}
                          />
                        )}
                      />
                    </div>
                  ))}
                </div>
              </div>
            </SeccionFormulario>

            <SeccionTamanos soloLectura={soloLectura} />
          </fieldset>

          <SeccionImagenes
            imagenes={imagenes}
            principal={principal}
            soloLectura={soloLectura || guardando}
            alAgregar={agregarImagenes}
            alCambiarTexto={(clave, texto) => actualizarImagen(clave, { texto, error: null })}
            alMover={moverImagen}
            alMarcarPrincipal={setPrincipal}
            alEliminar={(imagen) => (imagen.id === null ? quitarLocal(imagen) : setPorEliminar(imagen))}
          />

          <div role="alert">
            {errorGeneral && (
              <p className="flex gap-2 rounded-sm bg-peligro-suave p-4 text-pretty text-peligro">
                <IconoAlerta tamano={18} className="mt-0.5 shrink-0" />
                {errorGeneral}
              </p>
            )}
          </div>

          <div className="sticky bottom-0 z-20 -mx-4 flex flex-col-reverse gap-3 border-t border-linea bg-crema/90 px-4 py-4 backdrop-blur-md sm:-mx-6 sm:flex-row sm:items-center sm:justify-end sm:px-6 lg:-mx-9 lg:px-9">
            {hayCambios && (
              <p className="flex items-center gap-2 text-sm text-tinta sm:me-auto">
                <span aria-hidden className="size-2 rounded-full bg-dorado" />
                Cambios sin guardar
              </p>
            )}
            <Button variante="outline" onClick={() => aviso.salir("/panel/productos")}>
              {soloLectura ? "Volver a productos" : "Cancelar"}
            </Button>
            {guardado?.activo && (
              <Link
                href={`/productos/${guardado.slug}`}
                target="_blank"
                rel="noopener noreferrer"
                className={clasesBoton({ variante: "outline" })}
              >
                <IconoTienda tamano={18} />
                Ver en tienda
                <span className="sr-only">(se abre en otra pestaña)</span>
              </Link>
            )}
            {!soloLectura && (
              <Button type="submit" aria-disabled={guardando}>
                {guardando ? <IconoCargando tamano={18} /> : <IconoCheckCirculo tamano={18} />}
                {guardado ? "Guardar cambios" : "Crear producto"}
              </Button>
            )}
          </div>
        </form>
      </FormProvider>

      {/* Fuera del <form>: un <dialog> con su propio formulario no puede ir anidado */}
      <ModalCategoria
        abierto={modalCategoria}
        principales={categorias}
        alCerrar={() => setModalCategoria(false)}
        alCrear={(categoria) => {
          alCrearCategoria();
          setValue("categoria_id", String(categoria.id), { shouldDirty: true, shouldValidate: true });
          toast.exito(`Categoría «${categoria.nombre}» creada.`);
        }}
      />
      <ModalConfirmacion
        abierto={porEliminar !== null}
        alCerrar={() => setPorEliminar(null)}
        alConfirmar={eliminarGuardada}
        titulo="¿Eliminar esta imagen?"
        descripcion="Se quita del producto ahora mismo, aunque no guardes el resto de cambios. No se puede deshacer."
        textoConfirmar="Eliminar imagen"
        destructiva
        procesando={eliminando}
      />
      <ModalConfirmacion
        abierto={aviso.destino !== null}
        alCerrar={aviso.cancelar}
        alConfirmar={aviso.confirmar}
        titulo="¿Salir sin guardar?"
        descripcion="Tienes cambios en este producto que todavía no se guardaron. Si sales, se pierden."
        textoConfirmar="Salir sin guardar"
        textoCancelar="Seguir editando"
        destructiva
      />
    </div>
  );
}
