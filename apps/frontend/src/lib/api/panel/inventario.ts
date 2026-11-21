import type {
  DatosAjuste,
  DatosEntrada,
  FiltrosInventario,
  FiltrosMovimientos,
  Movimiento,
  PaginaPanel,
  ResumenInventario,
  StockActualizado,
  StockPanel,
} from "@/types/panel";

import { api } from "../cliente";
import { construirConsulta } from "./consulta";

export function listarStock(filtros: FiltrosInventario = {}, opciones?: { signal?: AbortSignal }) {
  return api.get<PaginaPanel<StockPanel>>(`panel/inventario/${construirConsulta(filtros)}`, opciones);
}

export function obtenerResumen(opciones?: { signal?: AbortSignal }) {
  return api.get<ResumenInventario>("panel/inventario/resumen/", opciones);
}

export function cambiarMinimo(varianteId: number, umbralStockBajo: number) {
  return api.patch<StockPanel>(`panel/inventario/${varianteId}/umbral/`, {
    umbral_stock_bajo: umbralStockBajo,
  });
}

export function registrarEntrada(datos: DatosEntrada) {
  return api.post<StockActualizado>("panel/inventario/entradas/", datos);
}

export function ajustarStock(datos: DatosAjuste) {
  return api.post<StockActualizado>("panel/inventario/ajustes/", datos);
}

export function listarMovimientos(
  filtros: FiltrosMovimientos = {},
  opciones?: { signal?: AbortSignal },
) {
  return api.get<PaginaPanel<Movimiento>>(
    `panel/inventario/movimientos/${construirConsulta(filtros)}`,
    opciones,
  );
}
