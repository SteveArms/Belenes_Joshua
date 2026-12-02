"use client";

import { useEffect } from "react";

import { Button } from "@/components/ui/Button";
import { IconoActualizar } from "@/components/ui/Iconos";
import { metricas as api } from "@/lib/api/panel";
import { formatearHora, mensajeDeError } from "@/lib/panel/formato";
import { fijarMensajesNuevos } from "@/lib/panel/mensajesNuevos";
import { useConsulta } from "@/lib/panel/useConsulta";

import { EncabezadoPagina } from "../EncabezadoPagina";
import { EstadoError } from "../EstadoError";
import { EstadoVacio } from "../TablaDatos";
import { GraficoVentas } from "./GraficoVentas";
import { ListaStockBajo } from "./ListaStockBajo";
import { TarjetasMetricas } from "./TarjetasMetricas";

function Esqueleto() {
  const bloque = "rounded-lg bg-blanco shadow-tarjeta motion-safe:animate-pulse";
  return (
    <div aria-hidden className="flex flex-col gap-8">
      <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-4">
        {[1, 2, 3, 4].map((n) => (
          <div key={n} className={`${bloque} h-40`} />
        ))}
      </div>
      <div className="grid grid-cols-1 gap-8 xl:grid-cols-[minmax(0,1fr)_24rem]">
        <div className={`${bloque} h-[30rem]`} />
        <div className={`${bloque} h-[30rem]`} />
      </div>
    </div>
  );
}

export function ResumenInicio() {
  const consulta = useConsulta("metricas", (signal) => api.obtenerMetricas({ signal }));
  const { datos, error, cargando, recibidoEn, recargar } = consulta;
  const nuevos = datos?.contacto?.nuevos;

  useEffect(() => {
    if (nuevos !== undefined) fijarMensajesNuevos(nuevos);
  }, [nuevos]);

  return (
    <div className="flex flex-col gap-8">
      <EncabezadoPagina
        etiqueta="Resumen de taller & tienda"
        titulo="Panorama general"
        acciones={
          <>
            <p role="status" className="text-tinta tabular-nums">
              {cargando ? "Actualizando…" : recibidoEn && `Actualizado hoy · ${formatearHora(recibidoEn)}`}
            </p>
            <Button onClick={recargar} aria-disabled={cargando}>
              <IconoActualizar tamano={18} />
              Actualizar
            </Button>
          </>
        }
      />

      {error ? (
        <EstadoError
          mensaje={mensajeDeError(error, "No se pudieron cargar las métricas.")}
          alReintentar={recargar}
        />
      ) : !datos ? (
        <Esqueleto />
      ) : !datos.pedidos && !datos.ventas && !datos.inventario && !datos.contacto ? (
        <div className="rounded-lg border border-transparent bg-blanco px-6 py-14 shadow-tarjeta">
          <EstadoVacio
            titulo="Tu rol no tiene métricas en el inicio"
            descripcion="Usa el menú para ir a las secciones que gestionas."
          />
        </div>
      ) : (
        <div className={`flex flex-col gap-8 transition-opacity duration-150 ${cargando ? "opacity-60" : ""}`}>
          <TarjetasMetricas metricas={datos} />
          {(datos.ventas || datos.inventario) && (
            <div
              className={`grid grid-cols-1 items-start gap-8 ${
                datos.ventas && datos.inventario ? "xl:grid-cols-[minmax(0,1fr)_24rem]" : ""
              }`}
            >
              {datos.ventas && (
                <div className="min-w-0">
                  <GraficoVentas ventas={datos.ventas} />
                </div>
              )}
              {datos.inventario && <ListaStockBajo variantes={datos.inventario.variantes} />}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
