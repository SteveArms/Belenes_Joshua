import Link from "next/link";

import { IconoAlerta, IconoBilletes, IconoCorreo, IconoRecibo, IconoTendencia } from "@/components/ui/Iconos";
import { formatearPrecio } from "@/lib/formato";
import { formatearVariacion } from "@/lib/panel/formato";
import type { Metricas } from "@/types/panel";

import { Insignia } from "../EstadoBadge";
import { TarjetaMetrica } from "../TarjetaMetrica";

const porcentaje = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 1 });

export function TarjetasMetricas({ metricas }: { metricas: Metricas }) {
  const { pedidos, ventas, inventario, contacto } = metricas;
  return (
    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 xl:grid-cols-4">
      {pedidos && (
        <TarjetaMetrica
          etiqueta="Pedidos pendientes"
          valor={pedidos.pendientes}
          adorno={
            pedidos.pendientes > 0 ? (
              <Insignia tono="aviso" punto>
                Por atender
              </Insignia>
            ) : (
              <IconoRecibo tamano={24} className="text-marino-oscuro" />
            )
          }
          detalle={
            pedidos.urgentes > 0 && (
              <span title={`Vencen en menos de ${pedidos.horas_urgente} horas`}>
                {pedidos.urgentes === 1 ? "1 urgente" : `${pedidos.urgentes} urgentes`}
              </span>
            )
          }
        />
      )}
      {ventas && (
        <TarjetaMetrica
          etiqueta="Ventas de hoy"
          valor={formatearPrecio(ventas.hoy)}
          tono="dorado"
          adorno={<IconoBilletes tamano={24} className="text-dorado-oscuro" />}
          detalle={
            ventas.variacion_porcentaje !== null && (
              <>{formatearVariacion(ventas.variacion_porcentaje)} vs ayer</>
            )
          }
        />
      )}
      {ventas && (
        <TarjetaMetrica
          etiqueta="Ventas del mes"
          valor={formatearPrecio(ventas.mes)}
          tono="dorado"
          adorno={<IconoTendencia tamano={24} className="text-dorado-oscuro" />}
          detalle={
            ventas.porcentaje_meta !== null && (
              <>Meta {porcentaje.format(ventas.porcentaje_meta)} %</>
            )
          }
        />
      )}
      {inventario && (
        <TarjetaMetrica
          etiqueta="Stock bajo"
          valor={inventario.stock_bajo}
          tono={inventario.stock_bajo > 0 ? "peligro" : "marino"}
          adorno={
            inventario.stock_bajo > 0 && (
              <Insignia tono="peligro" icono={<IconoAlerta tamano={14} />}>
                Atención
              </Insignia>
            )
          }
          detalle={inventario.stock_bajo > 0 ? "Piezas críticas" : "Todo en orden"}
        />
      )}
      {contacto && (
        <TarjetaMetrica
          etiqueta="Mensajes nuevos"
          valor={contacto.nuevos}
          adorno={
            contacto.nuevos > 0 ? (
              <Insignia tono="aviso" punto>
                Sin leer
              </Insignia>
            ) : (
              <IconoCorreo tamano={24} className="text-marino-oscuro" />
            )
          }
          detalle={
            <Link
              href={contacto.nuevos > 0 ? "/panel/mensajes?estado=nuevo" : "/panel/mensajes"}
              className="font-semibold text-marino-oscuro underline underline-offset-4 hover:text-dorado-oscuro"
            >
              {contacto.nuevos > 0 ? "Ver mensajes nuevos" : "Ir a la bandeja"}
            </Link>
          }
        />
      )}
    </div>
  );
}
