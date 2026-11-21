"use client";

import { useState } from "react";

import { IconoArchivo, IconoCheckCirculo } from "@/components/ui/Iconos";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi } from "@/lib/api";
import { inventario as api } from "@/lib/api/panel";
import { mensajeDeError } from "@/lib/panel/formato";
import type { StockPanel } from "@/types/panel";

import { ModalConfirmacion } from "../ModalConfirmacion";
import { CampoSelect } from "../productos/Campos";

const OTRO = "otro";
const MOTIVOS_ENTRADA = ["Producción de taller", "Compra a proveedor", "Devolución de cliente"];
const MOTIVOS_AJUSTE = ["Conteo físico", "Pieza dañada o perdida", "Corrección de un error"];

function nombreVariante(stock: StockPanel) {
  return stock.producto ?? `Variante ${stock.variante_id}`;
}

function ProductoSeleccionado({ stock }: { stock: StockPanel }) {
  return (
    <div className="flex items-start justify-between gap-4 rounded-md bg-crema p-5">
      <div className="min-w-0">
        <p className="text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase">Producto seleccionado</p>
        <p className="mt-1 text-lg text-pretty text-marino-oscuro">{nombreVariante(stock)}</p>
      </div>
      <div className="shrink-0 text-end">
        <p className="text-xs font-semibold tracking-[0.12em] text-marino-oscuro uppercase">Tamaño</p>
        <p className="mt-1 inline-block rounded-sm bg-dorado-suave px-2 py-0.5 text-sm font-semibold text-dorado-oscuro">
          {stock.tamano ?? "—"}
        </p>
      </div>
    </div>
  );
}

function CampoMotivo({
  opciones,
  motivo,
  otro,
  alCambiarMotivo,
  alCambiarOtro,
  error,
}: {
  opciones: string[];
  motivo: string;
  otro: string;
  alCambiarMotivo: (valor: string) => void;
  alCambiarOtro: (valor: string) => void;
  error?: string;
}) {
  return (
    <>
      <CampoSelect
        etiqueta="Motivo"
        value={motivo}
        onChange={(evento) => alCambiarMotivo(evento.target.value)}
        error={motivo === OTRO ? undefined : error}
      >
        {opciones.map((opcion) => (
          <option key={opcion} value={opcion}>
            {opcion}
          </option>
        ))}
        <option value={OTRO}>Otro motivo…</option>
      </CampoSelect>
      {motivo === OTRO && (
        <Input
          etiqueta="Describe el motivo"
          variante="relleno"
          etiquetaMayusculas
          maxLength={255}
          value={otro}
          onChange={(evento) => alCambiarOtro(evento.target.value)}
          placeholder="Llegó un pedido especial del taller de Cusco"
          error={error}
        />
      )}
    </>
  );
}

function useMotivo(opciones: string[]) {
  const [motivo, setMotivo] = useState(opciones[0]);
  const [otro, setOtro] = useState("");
  return {
    motivo,
    otro,
    setMotivo,
    setOtro,
    texto: (motivo === OTRO ? otro : motivo).trim(),
  };
}

interface PropsModal {
  stock: StockPanel;
  alCerrar: () => void;
  alGuardar: () => void;
}

/** Suma unidades a una variante. */
export function ModalEntrada({ stock, alCerrar, alGuardar }: PropsModal) {
  const toast = useToast();
  const motivo = useMotivo(MOTIVOS_ENTRADA);
  const [cantidad, setCantidad] = useState("");
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [enviando, setEnviando] = useState(false);

  async function confirmar() {
    const numero = Number(cantidad);
    const nuevos: Record<string, string> = {};
    if (!Number.isInteger(numero) || numero < 1) nuevos.cantidad = "Escribe una cantidad entera mayor que cero.";
    if (!motivo.texto) nuevos.motivo = "Escribe el motivo de la entrada.";
    setErrores(nuevos);
    if (Object.keys(nuevos).length) return;

    setEnviando(true);
    try {
      const resultado = await api.registrarEntrada({
        variante_id: stock.variante_id,
        cantidad: numero,
        motivo: motivo.texto,
      });
      toast.exito(`Entrada registrada: ahora hay ${resultado.disponible} unidades de ${nombreVariante(stock)}.`);
      alGuardar();
    } catch (error) {
      setErrores(erroresDeApi(error, "No se pudo registrar la entrada."));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <ModalConfirmacion
      abierto
      variante="marino"
      icono={<IconoArchivo tamano={24} />}
      titulo="Registrar entrada de inventario"
      alCerrar={alCerrar}
      alConfirmar={confirmar}
      textoConfirmar="Confirmar entrada"
      textoCancelar="Cancelar"
      iconoConfirmar={<IconoCheckCirculo tamano={18} />}
      procesando={enviando}
    >
      <ProductoSeleccionado stock={stock} />
      <Input
        etiqueta="Cantidad a ingresar"
        variante="relleno"
        etiquetaMayusculas
        type="number"
        inputMode="numeric"
        min={1}
        step={1}
        value={cantidad}
        onChange={(evento) => setCantidad(evento.target.value)}
        placeholder="10"
        ayuda={`Ahora hay ${stock.disponible} unidades.`}
        error={errores.cantidad}
        data-autofocus
      />
      <CampoMotivo
        opciones={MOTIVOS_ENTRADA}
        motivo={motivo.motivo}
        otro={motivo.otro}
        alCambiarMotivo={motivo.setMotivo}
        alCambiarOtro={motivo.setOtro}
        error={errores.motivo}
      />
      {errores.general && <AvisoError mensaje={errores.general} />}
    </ModalConfirmacion>
  );
}

/** Corrige la cantidad disponible y el mínimo de una variante. */
export function ModalAjuste({ stock, alCerrar, alGuardar }: PropsModal) {
  const toast = useToast();
  const motivo = useMotivo(MOTIVOS_AJUSTE);
  const [cantidad, setCantidad] = useState(String(stock.disponible));
  const [minimo, setMinimo] = useState(String(stock.umbral_stock_bajo));
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [enviando, setEnviando] = useState(false);

  async function confirmar() {
    const nuevaCantidad = Number(cantidad);
    const nuevoMinimo = Number(minimo);
    const cambiaCantidad = nuevaCantidad !== stock.disponible;
    const cambiaMinimo = nuevoMinimo !== stock.umbral_stock_bajo;
    const nuevos: Record<string, string> = {};
    if (!Number.isInteger(nuevaCantidad) || nuevaCantidad < 0) {
      nuevos.nueva_cantidad = "Escribe una cantidad entera, cero o mayor.";
    } else if (nuevaCantidad < stock.reservado) {
      nuevos.nueva_cantidad = `No puede ser menor que lo reservado en pedidos (${stock.reservado}).`;
    }
    if (!Number.isInteger(nuevoMinimo) || nuevoMinimo < 0) nuevos.umbral_stock_bajo = "Escribe un número entero, cero o mayor.";
    if (cambiaCantidad && !motivo.texto) nuevos.motivo = "Escribe el motivo del ajuste.";
    if (!Object.keys(nuevos).length && !cambiaCantidad && !cambiaMinimo) {
      nuevos.general = "No cambiaste la cantidad ni el mínimo.";
    }
    setErrores(nuevos);
    if (Object.keys(nuevos).length) return;

    setEnviando(true);
    try {
      if (cambiaCantidad) {
        await api.ajustarStock({ variante_id: stock.variante_id, nueva_cantidad: nuevaCantidad, motivo: motivo.texto });
      }
      if (cambiaMinimo) await api.cambiarMinimo(stock.variante_id, nuevoMinimo);
      toast.exito(`Stock de ${nombreVariante(stock)} actualizado.`);
      alGuardar();
    } catch (error) {
      setErrores(erroresDeApi(error, "No se pudo ajustar el stock."));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <ModalConfirmacion
      abierto
      variante="marino"
      icono={<IconoArchivo tamano={24} />}
      titulo="Ajustar stock"
      alCerrar={alCerrar}
      alConfirmar={confirmar}
      textoConfirmar="Guardar ajuste"
      textoCancelar="Cancelar"
      iconoConfirmar={<IconoCheckCirculo tamano={18} />}
      procesando={enviando}
    >
      <ProductoSeleccionado stock={stock} />
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
        <Input
          etiqueta="Cantidad disponible"
          variante="relleno"
          etiquetaMayusculas
          type="number"
          inputMode="numeric"
          min={stock.reservado}
          step={1}
          value={cantidad}
          onChange={(evento) => setCantidad(evento.target.value)}
          ayuda={stock.reservado ? `${stock.reservado} reservadas en pedidos.` : "Lo que hay físicamente."}
          error={errores.nueva_cantidad}
          data-autofocus
        />
        <Input
          etiqueta="Mínimo"
          variante="relleno"
          etiquetaMayusculas
          type="number"
          inputMode="numeric"
          min={0}
          step={1}
          value={minimo}
          onChange={(evento) => setMinimo(evento.target.value)}
          ayuda="Con esto o menos, pasa a stock bajo."
          error={errores.umbral_stock_bajo}
        />
      </div>
      <CampoMotivo
        opciones={MOTIVOS_AJUSTE}
        motivo={motivo.motivo}
        otro={motivo.otro}
        alCambiarMotivo={motivo.setMotivo}
        alCambiarOtro={motivo.setOtro}
        error={errores.motivo}
      />
      {errores.general && <AvisoError mensaje={errores.general} />}
    </ModalConfirmacion>
  );
}

function AvisoError({ mensaje }: { mensaje: string }) {
  return (
    <p role="alert" className="rounded-sm bg-peligro-suave px-4 py-3 text-sm text-pretty text-peligro">
      {mensaje}
    </p>
  );
}

function erroresDeApi(error: unknown, porDefecto: string): Record<string, string> {
  if (error instanceof ErrorApi && Object.keys(error.campos).length) {
    return Object.fromEntries(Object.entries(error.campos).map(([campo, m]) => [campo, m.join(" ")]));
  }
  return { general: mensajeDeError(error, porDefecto) };
}
