"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState, type FormEvent, type ReactNode } from "react";
import { useForm, useWatch, type UseFormRegisterReturn } from "react-hook-form";

import { useAuth } from "@/components/auth/AuthProvider";
import {
  AlertaFormulario,
  aplicarErroresApi,
  BotonEnviar,
} from "@/components/auth/formulario";
import { useCarrito } from "@/components/carrito/CarritoProvider";
import { PasosCompra } from "@/components/carrito/PasosCompra";
import { Card } from "@/components/ui/Card";
import { Container } from "@/components/ui/Container";
import {
  IconoAlerta,
  IconoBolsa,
  IconoCamion,
  IconoCasa,
  IconoChevronAbajo,
  IconoWhatsapp,
} from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi, facturacion, usuarios } from "@/lib/api";
import { formatearPrecio } from "@/lib/formato";
import { CAMPOS_PEDIDO, esquemaPedido, type DatosFormularioPedido } from "@/lib/validacion/pedido";
import { esCelular, normalizarCelular } from "@/lib/validacion/usuarios";
import type { ConfiguracionTienda, Cotizacion, DatosPedido, MetodoEntrega } from "@/types/facturacion";
import type { Direccion } from "@/types/usuario";

import { piezas, ResumenCheckout, totalElegido } from "./ResumenCheckout";

const ID_FORMULARIO = "formulario-pedido";
const RUTA_CHECKOUT = "/checkout";
const OTRA_DIRECCION = "otra";
const ERRORES_DE_STOCK = new Set(["carrito_con_problemas", "stock_insuficiente"]);
const ERRORES_DE_CARRITO = new Set(["carrito_vacio", "carrito_no_activo"]);
const AVISO_STOCK =
  "Algunos productos ya no tienen stock suficiente. Revisa los marcados en tu carrito para continuar.";

const VALORES_INICIALES: DatosFormularioPedido = {
  nombre_completo: "",
  telefono: "",
  email: "",
  notas: "",
  metodo_entrega: "recojo_local",
  direccion: "",
  distrito: "",
  referencia: "",
};

export function PaginaCheckout({ configuracion }: { configuracion: ConfiguracionTienda | null }) {
  const { resumen, cargando, recargar, vaciarLocal } = useCarrito();
  const { usuario, cargando: cargandoSesion, actualizarUsuario } = useAuth();
  const router = useRouter();
  const toast = useToast();
  const finalizado = useRef(false);
  const alerta = useRef<HTMLDivElement>(null);
  const [guardarCelular, setGuardarCelular] = useState(true);
  const [redirigiendo, setRedirigiendo] = useState(false);
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);
  const [cotizacion, setCotizacion] = useState<Cotizacion | null>(null);
  const [direcciones, setDirecciones] = useState<Direccion[]>([]);
  const [direccionElegida, setDireccionElegida] = useState(OTRA_DIRECCION);

  const {
    register,
    handleSubmit,
    setError,
    setValue,
    getValues,
    control,
    formState: { errors, isSubmitting },
  } = useForm<DatosFormularioPedido, unknown, DatosPedido>({
    resolver: zodResolver(esquemaPedido),
    defaultValues: VALORES_INICIALES,
  });

  const metodo: MetodoEntrega = useWatch({ control, name: "metodo_entrega" });
  const enviando = isSubmitting || redirigiendo;

  const debeVolver =
    !cargando && (!resumen || resumen.items.length === 0 || !resumen.puede_continuar);
  const sinSesion = !cargandoSesion && !usuario;
  const cuentaSinCelular = usuario ? !esCelular(normalizarCelular(usuario.telefono)) : false;

  useEffect(() => {
    if (sinSesion && !finalizado.current) router.replace(`/login?siguiente=${RUTA_CHECKOUT}`);
  }, [sinSesion, router]);

  useEffect(() => {
    if (debeVolver && !finalizado.current) router.replace("/carrito");
  }, [debeVolver, router]);

  const claveCarrito = resumen ? `${resumen.subtotal}|${resumen.total_unidades}` : null;
  useEffect(() => {
    if (!claveCarrito) return;
    const control = new AbortController();
    facturacion
      .obtenerCotizacion({ signal: control.signal })
      .then(setCotizacion)
      .catch(() => {});
    return () => control.abort();
  }, [claveCarrito]);

  useEffect(() => {
    if (!usuario) return;
    const rellenar = (campo: "nombre_completo" | "telefono" | "email", valor: string) => {
      if (valor && !getValues(campo)) setValue(campo, valor);
    };
    rellenar("nombre_completo", `${usuario.first_name} ${usuario.last_name}`.trim());
    rellenar("email", usuario.email);
    const celular = normalizarCelular(usuario.telefono);
    if (esCelular(celular)) rellenar("telefono", celular);

    let vigente = true;
    usuarios
      .listarDirecciones()
      .then((lista) => {
        if (!vigente) return;
        setDirecciones(lista);
        const principal = lista.find((d) => d.es_principal) ?? lista[0];
        if (principal && !getValues("direccion")) {
          setValue("direccion", principal.direccion);
          setValue("distrito", principal.ciudad);
          setValue("referencia", principal.referencia);
          setDireccionElegida(String(principal.id));
        }
      })
      .catch(() => {});
    return () => {
      vigente = false;
    };
  }, [usuario, getValues, setValue]);

  useEffect(() => {
    if (errorGeneral) alerta.current?.scrollIntoView({ block: "center" });
  }, [errorGeneral]);

  function elegirDireccion(valor: string) {
    setDireccionElegida(valor);
    const elegida = direcciones.find((d) => String(d.id) === valor);
    setValue("direccion", elegida?.direccion ?? "");
    setValue("distrito", elegida?.ciudad ?? "");
    setValue("referencia", elegida?.referencia ?? "");
  }

  async function confirmar(datos: DatosPedido) {
    setErrorGeneral(null);
    try {
      const pedido = await facturacion.crearPedido(datos);
      finalizado.current = true;
      setRedirigiendo(true);
      vaciarLocal();
      if (cuentaSinCelular && guardarCelular) {
        usuarios
          .actualizarPerfil({ telefono: datos.telefono })
          .then(actualizarUsuario)
          .catch(() => {});
      }
      const codigo = encodeURIComponent(pedido.codigo);
      router.push(`/pedido/${codigo}?t=${encodeURIComponent(pedido.token_acceso)}`);
    } catch (error) {
      if (error instanceof ErrorApi && ERRORES_DE_STOCK.has(error.codigo)) {
        finalizado.current = true;
        toast.error(AVISO_STOCK);
        await recargar();
        router.push("/carrito");
        return;
      }
      if (error instanceof ErrorApi && ERRORES_DE_CARRITO.has(error.codigo)) {
        finalizado.current = true;
        await recargar();
        router.replace("/carrito");
        return;
      }
      setErrorGeneral(aplicarErroresApi(error, setError, CAMPOS_PEDIDO));
    }
  }

  function alEnviar(evento: FormEvent<HTMLFormElement>) {
    if (enviando) return evento.preventDefault();
    return handleSubmit(confirmar)(evento);
  }

  if (!usuario || !resumen || debeVolver) return <EsqueletoCheckout />;

  const total = totalElegido(cotizacion, metodo);
  const costoDomicilio = cotizacion?.entregas.envio_domicilio.costo_envio ??
    configuracion?.costo_envio_domicilio;

  return (
    <div className="lg:pb-20">
      <Container className="pt-6 sm:pt-8">
        <PasosCompra actual={1} />

        <div className="mt-8 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-xs font-semibold tracking-[0.15em] text-dorado-oscuro uppercase">
              Sin pagos en línea
            </p>
            <h1 className="mt-3 font-serif text-3xl leading-tight font-bold text-balance text-marino-oscuro sm:text-4xl lg:text-5xl">
              Finalizar pedido
            </h1>
          </div>
          <p className="flex items-center gap-2 text-sm text-tinta">
            <IconoWhatsapp tamano={16} className="shrink-0 text-olivo-oscuro" />
            Pago y entrega coordinados por WhatsApp
          </p>
        </div>
      </Container>

      <Container className="mt-8">
        <details className="group mb-6 rounded-lg bg-blanco shadow-tarjeta lg:hidden">
          <summary className="flex min-h-14 cursor-pointer list-none items-center justify-between gap-4 px-4 py-3 [&::-webkit-details-marker]:hidden">
            <span className="flex items-center gap-3">
              <IconoBolsa tamano={18} className="shrink-0 text-dorado" />
              <span className="flex flex-col">
                <span className="font-semibold text-marino-oscuro">Resumen del pedido</span>
                <span className="text-sm text-tinta">{piezas(resumen.total_unidades)}</span>
              </span>
            </span>
            <span className="flex items-center gap-2">
              <span className="font-serif text-xl font-bold text-dorado-oscuro tabular-nums">
                {total ?? "—"}
              </span>
              <IconoChevronAbajo
                tamano={18}
                className="shrink-0 text-marino-oscuro transition-transform duration-200 ease-out group-open:rotate-180"
              />
            </span>
          </summary>
          <div className="border-t border-linea p-4">
            <ResumenCheckout
              resumen={resumen}
              cotizacion={cotizacion}
              metodo={metodo}
              conTitulo={false}
            />
          </div>
        </details>

        <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_24rem] lg:items-start xl:grid-cols-[minmax(0,1fr)_28rem]">
          <form
            id={ID_FORMULARIO}
            noValidate
            onSubmit={alEnviar}
            className="flex flex-col gap-6"
          >
            <Seccion numero={1} titulo="Datos de contacto">
              <div className="grid gap-5 sm:grid-cols-2">
                <Input
                  etiqueta="Nombre completo"
                  variante="relleno"
                  autoComplete="name"
                  classNameContenedor="sm:col-span-2"
                  error={errors.nombre_completo?.message}
                  {...register("nombre_completo")}
                />
                <Input
                  etiqueta="Celular / WhatsApp"
                  variante="relleno"
                  type="tel"
                  inputMode="numeric"
                  autoComplete="tel-national"
                  placeholder="987654321"
                  icono={<span className="text-sm text-tinta">+51</span>}
                  error={errors.telefono?.message}
                  {...register("telefono")}
                />
                <Input
                  etiqueta="Correo electrónico"
                  variante="relleno"
                  type="email"
                  autoComplete="email"
                  placeholder="nombre@ejemplo.com"
                  accionEtiqueta={<span className="text-xs text-tinta">Opcional</span>}
                  error={errors.email?.message}
                  {...register("email")}
                />
              </div>
              {cuentaSinCelular ? (
                <label className="mt-5 flex cursor-pointer items-start gap-3 text-sm text-tinta">
                  <input
                    type="checkbox"
                    checked={guardarCelular}
                    onChange={(evento) => setGuardarCelular(evento.target.checked)}
                    className="mt-0.5 size-4 shrink-0 accent-marino"
                  />
                  Guardar este celular en mi cuenta para mis próximos pedidos
                </label>
              ) : null}
            </Seccion>

            <Seccion numero={2} titulo="Entrega">
              <fieldset>
                <legend className="sr-only">Elige cómo recibir tu pedido</legend>
                <div className="flex flex-col gap-3">
                  <OpcionEntrega
                    valor="recojo_local"
                    titulo="Recojo en el local"
                    precio="Gratis"
                    descripcion="Recoge tu pedido en nuestro taller cuando lo coordinemos."
                    icono={<IconoCasa tamano={18} />}
                    registro={register("metodo_entrega")}
                  />
                  <OpcionEntrega
                    valor="envio_domicilio"
                    titulo="Envío a domicilio"
                    precio={costoDomicilio ? formatearPrecio(costoDomicilio) : ""}
                    descripcion="Lo llevamos a tu casa. El costo puede variar según el distrito."
                    icono={<IconoCamion tamano={18} />}
                    registro={register("metodo_entrega")}
                  />
                </div>
              </fieldset>

              <div className="mt-5 rounded-md bg-crema p-4 sm:p-5">
                {metodo === "recojo_local" ? (
                  <DatosLocal configuracion={configuracion} />
                ) : (
                  <div className="grid gap-5 sm:grid-cols-2">
                    {direcciones.length > 0 ? (
                      <SelectorDireccion
                        direcciones={direcciones}
                        valor={direccionElegida}
                        alCambiar={elegirDireccion}
                      />
                    ) : null}
                    <Input
                      etiqueta="Dirección"
                      autoComplete="street-address"
                      placeholder="Av. Ejército 1020, dpto. 302"
                      classNameContenedor="sm:col-span-2"
                      error={errors.direccion?.message}
                      {...register("direccion")}
                    />
                    <Input
                      etiqueta="Distrito"
                      autoComplete="address-level3"
                      placeholder="Cayma"
                      error={errors.distrito?.message}
                      {...register("distrito")}
                    />
                    <Input
                      etiqueta="Referencia"
                      placeholder="Frente al parque, puerta verde"
                      error={errors.referencia?.message}
                      {...register("referencia")}
                    />
                  </div>
                )}
              </div>
            </Seccion>

            <Seccion numero={3} titulo="Pago por WhatsApp">
              <div className="flex gap-3 rounded-md bg-olivo-suave p-4 text-olivo-oscuro">
                <IconoWhatsapp tamano={20} className="mt-0.5 shrink-0" />
                <p className="text-sm text-pretty">
                  Al confirmar, se abrirá WhatsApp con tu pedido para coordinar el pago (Yape, Plin
                  o transferencia) y la entrega.
                  {configuracion ? (
                    <>
                      {" "}
                      <strong className="font-semibold">
                        Reservamos tus productos por {configuracion.horas_reserva} horas.
                      </strong>
                    </>
                  ) : null}
                </p>
              </div>

              <CampoNotas
                error={errors.notas?.message}
                registro={register("notas")}
                className="mt-5"
              />

              <div ref={alerta} className="mt-5 empty:hidden">
                <AlertaFormulario mensaje={errorGeneral} />
              </div>

              <div className="mt-5 max-lg:hidden">
                <BotonConfirmar enviando={enviando} />
                <p className="mt-3 text-center text-sm text-tinta">
                  No se cobra nada en esta página.
                </p>
              </div>
            </Seccion>

            <div className="sticky bottom-0 z-30 -mx-4 border-t border-linea bg-blanco/95 px-4 py-3 shadow-tarjeta backdrop-blur-md sm:-mx-6 sm:px-6 lg:hidden">
              <div className="flex items-center justify-between gap-4">
                <p className="flex flex-col">
                  <span className="text-xs font-semibold tracking-wider text-tinta uppercase">
                    Total
                  </span>
                  <span className="font-serif text-2xl leading-none font-bold text-dorado-oscuro tabular-nums">
                    {total ?? "—"}
                  </span>
                </p>
                <BotonConfirmar enviando={enviando} className="flex-1 px-4 sm:flex-none" />
              </div>
            </div>
          </form>

          <aside aria-label="Resumen del pedido" className="max-lg:hidden lg:sticky lg:top-26">
            <Card>
              <ResumenCheckout resumen={resumen} cotizacion={cotizacion} metodo={metodo} />
            </Card>
          </aside>
        </div>
      </Container>
    </div>
  );
}

function Seccion({
  numero,
  titulo,
  children,
}: {
  numero: number;
  titulo: string;
  children: ReactNode;
}) {
  const id = useId();
  return (
    <Card as="section" aria-labelledby={id}>
      <h2 id={id} className="flex items-center gap-3 font-serif text-2xl font-bold text-marino-oscuro">
        <span
          aria-hidden
          className="flex size-7 shrink-0 items-center justify-center rounded-full border border-dorado font-sans text-xs font-semibold text-dorado-oscuro"
        >
          {numero}
        </span>
        {titulo}
      </h2>
      <div className="mt-6">{children}</div>
    </Card>
  );
}

function OpcionEntrega({
  valor,
  titulo,
  precio,
  descripcion,
  icono,
  registro,
}: {
  valor: MetodoEntrega;
  titulo: string;
  precio: string;
  descripcion: string;
  icono: ReactNode;
  registro: UseFormRegisterReturn;
}) {
  return (
    <label className="flex cursor-pointer gap-3 rounded-md border border-linea bg-blanco p-4 transition-colors duration-150 has-checked:border-marino has-checked:border-s-4 has-checked:border-s-dorado has-checked:bg-crema sm:gap-4 sm:p-5">
      <input type="radio" value={valor} className="mt-1 size-4 shrink-0 accent-marino" {...registro} />
      <span className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="flex items-start justify-between gap-4">
          <span className="flex items-center gap-2 font-semibold text-marino-oscuro">
            <span className="text-dorado">{icono}</span>
            {titulo}
          </span>
          <span className="font-serif font-bold whitespace-nowrap text-dorado-oscuro tabular-nums">
            {precio}
          </span>
        </span>
        <span className="text-sm text-pretty text-tinta">{descripcion}</span>
      </span>
    </label>
  );
}

function DatosLocal({ configuracion }: { configuracion: ConfiguracionTienda | null }) {
  const datos = configuracion
    ? [
        ["Dirección", configuracion.direccion_local],
        ["Horario", configuracion.horario_atencion],
        ["Referencia", configuracion.referencia_local],
      ].filter(([, valor]) => valor)
    : [];

  if (datos.length === 0) {
    return (
      <p className="text-sm text-pretty text-tinta">
        Te enviaremos la dirección y el horario del local por WhatsApp.
      </p>
    );
  }
  return (
    <dl className="grid gap-3 text-sm sm:grid-cols-[auto_minmax(0,1fr)] sm:gap-x-6">
      {datos.map(([etiqueta, valor]) => (
        <div key={etiqueta} className="contents">
          <dt className="font-semibold text-marino-oscuro">{etiqueta}</dt>
          <dd className="text-pretty text-tinta max-sm:-mt-2">{valor}</dd>
        </div>
      ))}
    </dl>
  );
}

function SelectorDireccion({
  direcciones,
  valor,
  alCambiar,
}: {
  direcciones: Direccion[];
  valor: string;
  alCambiar: (valor: string) => void;
}) {
  const id = useId();
  return (
    <div className="flex flex-col gap-1.5 sm:col-span-2">
      <label htmlFor={id} className="text-sm font-medium text-marino-oscuro">
        Dirección guardada
      </label>
      <select
        id={id}
        value={valor}
        onChange={(evento) => alCambiar(evento.target.value)}
        className="min-h-10 w-full rounded-sm border border-tinta-suave bg-blanco px-3 text-base text-tinta sm:text-sm"
      >
        {direcciones.map((direccion) => (
          <option key={direccion.id} value={direccion.id}>
            {direccion.direccion}, {direccion.ciudad}
          </option>
        ))}
        <option value={OTRA_DIRECCION}>Usar otra dirección</option>
      </select>
    </div>
  );
}

function CampoNotas({
  error,
  registro,
  className,
}: {
  error?: string;
  registro: UseFormRegisterReturn;
  className: string;
}) {
  const id = useId();
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <div className="flex items-baseline justify-between gap-4">
        <label htmlFor={id} className="text-sm font-medium text-marino-oscuro">
          Notas para el pedido
        </label>
        <span className="text-xs text-tinta">Opcional</span>
      </div>
      <textarea
        id={id}
        rows={3}
        placeholder="Es un regalo, llamar antes de llegar."
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${id}-error` : undefined}
        className="w-full rounded-sm border border-tinta-suave bg-crema px-3.5 py-3 text-base text-tinta placeholder:text-tinta-suave aria-invalid:border-peligro sm:text-sm"
        {...registro}
      />
      {error ? (
        <p id={`${id}-error`} className="flex gap-1.5 text-sm text-pretty text-peligro">
          <IconoAlerta tamano={16} className="mt-0.5 shrink-0" />
          {error}
        </p>
      ) : null}
    </div>
  );
}

function BotonConfirmar({ enviando, className = "w-full" }: { enviando: boolean; className?: string }) {
  return (
    <BotonEnviar enviando={enviando} className={className}>
      <IconoWhatsapp tamano={18} className="shrink-0" />
      Confirmar pedido por WhatsApp
    </BotonEnviar>
  );
}

const tono = "rounded-sm bg-linea motion-safe:animate-pulse";

function EsqueletoCheckout() {
  return (
    <Container className="pt-8 pb-20">
      <div role="status" aria-label="Cargando tu pedido">
        <div className={`h-3 w-64 ${tono}`} />
        <div className={`mt-8 h-3 w-40 ${tono}`} />
        <div className={`mt-4 h-12 w-full max-w-md ${tono}`} />
        <div className="mt-8 grid gap-8 lg:grid-cols-[minmax(0,1fr)_24rem] xl:grid-cols-[minmax(0,1fr)_28rem]">
          <div className="flex flex-col gap-6">
            <div className={`h-64 rounded-lg ${tono}`} />
            <div className={`h-56 rounded-lg ${tono}`} />
          </div>
          <div className={`h-96 rounded-lg ${tono} max-lg:hidden`} />
        </div>
      </div>
    </Container>
  );
}
