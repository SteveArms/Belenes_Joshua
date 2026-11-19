import { ImagenCloudinary } from "@/components/ui/ImagenCloudinary";
import { IconoBolsa } from "@/components/ui/Iconos";
import { formatearPrecio } from "@/lib/formato";
import type { ResumenCarrito } from "@/types/carrito";
import type { Cotizacion, MetodoEntrega } from "@/types/facturacion";

const plural = new Intl.PluralRules("es-PE");

export function piezas(cantidad: number) {
  return plural.select(cantidad) === "one" ? "1 pieza" : `${cantidad} piezas`;
}

/** Total del método elegido tal como lo calcula el backend; null mientras llega. */
export function totalElegido(cotizacion: Cotizacion | null, metodo: MetodoEntrega) {
  return cotizacion ? formatearPrecio(cotizacion.entregas[metodo].total) : null;
}

function textoEnvio(cotizacion: Cotizacion | null, metodo: MetodoEntrega) {
  if (!cotizacion) return "Calculando…";
  const { costo_envio } = cotizacion.entregas[metodo];
  return Number(costo_envio) === 0 ? "Gratis" : formatearPrecio(costo_envio);
}

interface Props {
  resumen: ResumenCarrito;
  cotizacion: Cotizacion | null;
  metodo: MetodoEntrega;
  /** Muestra el título; en el plegable de móvil ya lo pone el botón que lo abre. */
  conTitulo?: boolean;
}

export function ResumenCheckout({ resumen, cotizacion, metodo, conTitulo = true }: Props) {
  const total = totalElegido(cotizacion, metodo);

  return (
    <>
      {conTitulo ? (
        <div className="flex items-center justify-between gap-4 border-b border-linea pb-4">
          <h2 className="flex items-center gap-2 font-serif text-2xl font-bold text-marino-oscuro">
            <IconoBolsa tamano={20} className="shrink-0 text-dorado" />
            Resumen del pedido
          </h2>
          <span className="text-xs font-semibold tracking-wider whitespace-nowrap text-tinta uppercase">
            {piezas(resumen.total_unidades)}
          </span>
        </div>
      ) : null}

      <ul className={`flex flex-col gap-4 ${conTitulo ? "mt-5" : ""}`}>
        {resumen.items.map((item) => (
          <li key={item.id} className="flex gap-4">
            <div className="relative size-16 shrink-0">
              <div className="relative size-full overflow-hidden rounded-sm bg-crema">
                {item.imagen ? (
                  <ImagenCloudinary
                    src={item.imagen.url}
                    alt=""
                    fill
                    sizes="4rem"
                    className="object-cover outline -outline-offset-1 outline-black/10"
                  />
                ) : null}
              </div>
              <span
                aria-hidden
                className="absolute -end-2 -top-2 flex size-5 items-center justify-center rounded-full bg-marino text-xs font-semibold text-blanco tabular-nums"
              >
                {item.cantidad}
              </span>
            </div>
            <div className="min-w-0 flex-1">
              <p className="font-medium text-pretty text-marino-oscuro">{item.producto_nombre}</p>
              <p className="mt-1 text-sm text-tinta">
                <span className="whitespace-nowrap">Tamaño {item.variante_nombre}</span> ·{" "}
                <span className="whitespace-nowrap">Cantidad {item.cantidad}</span>
              </p>
            </div>
            <p className="font-serif font-bold whitespace-nowrap text-marino-oscuro tabular-nums">
              {formatearPrecio(item.subtotal)}
            </p>
          </li>
        ))}
      </ul>

      <dl className="mt-5 flex flex-col gap-3 border-t border-linea pt-5">
        <div className="flex items-baseline justify-between gap-4">
          <dt>Subtotal</dt>
          <dd className="font-semibold text-marino-oscuro tabular-nums">
            {formatearPrecio(cotizacion?.subtotal ?? resumen.subtotal)}
          </dd>
        </div>
        <div className="flex items-baseline justify-between gap-4">
          <dt>{metodo === "envio_domicilio" ? "Envío a domicilio" : "Recojo en el local"}</dt>
          <dd className="font-semibold text-dorado-oscuro tabular-nums">
            {textoEnvio(cotizacion, metodo)}
          </dd>
        </div>
      </dl>

      <div className="mt-5 flex items-end justify-between gap-4 border-t border-linea pt-5">
        <p className="flex flex-col">
          <span className="font-serif text-2xl font-bold text-marino-oscuro">Total a pagar</span>
          <span className="text-xs text-tinta">En soles, pago por WhatsApp</span>
        </p>
        <p className="font-serif text-3xl leading-none font-bold text-dorado-oscuro tabular-nums">
          {total ?? "—"}
        </p>
      </div>
    </>
  );
}
