import type { DatosVariante, ProductoPanel, VariantePanel } from "@/types/panel";
import type { DatosFormularioProducto, DatosFormularioVariante } from "@/lib/validacion/producto";

const vacioANull = (valor: string) => (valor.trim() === "" ? null : valor.trim());

export function valoresDesde(producto: ProductoPanel | null, variantePorDefecto: DatosFormularioVariante): DatosFormularioProducto {
  if (!producto) {
    return {
      nombre: "",
      slug: "",
      categoria_id: "",
      descripcion_corta: "",
      descripcion: "",
      disponible_desde: "",
      disponible_hasta: "",
      activo: true,
      es_destacado: false,
      variantes: [variantePorDefecto],
    };
  }
  return {
    nombre: producto.nombre,
    slug: producto.slug,
    categoria_id: String(producto.categoria_id),
    descripcion_corta: producto.descripcion_corta,
    descripcion: producto.descripcion,
    disponible_desde: producto.disponible_desde ?? "",
    disponible_hasta: producto.disponible_hasta ?? "",
    activo: producto.activo,
    es_destacado: producto.es_destacado,
    variantes: [...producto.variantes].sort((a, b) => a.orden - b.orden || a.id - b.id).map(varianteDesde),
  };
}

function medida(valor: string | null) {
  // "25.0" se muestra como "25".
  return valor === null ? "" : String(Number(valor));
}

function varianteDesde(variante: VariantePanel): DatosFormularioVariante {
  return {
    id: variante.id,
    clave: `v-${variante.id}`,
    nombre: variante.nombre,
    sku: variante.sku,
    precio: variante.precio,
    precio_anterior: variante.precio_anterior ?? "",
    alto_cm: medida(variante.alto_cm),
    ancho_cm: medida(variante.ancho_cm),
    activa: variante.activa,
  };
}

export function varianteAApi(variante: DatosFormularioVariante): DatosVariante {
  return {
    nombre: variante.nombre.trim(),
    sku: variante.sku.trim().toUpperCase(),
    precio: variante.precio.trim(),
    precio_anterior: vacioANull(variante.precio_anterior),
    alto_cm: vacioANull(variante.alto_cm),
    ancho_cm: vacioANull(variante.ancho_cm),
    activa: variante.activa,
  };
}

export function productoAApi(datos: DatosFormularioProducto) {
  return {
    nombre: datos.nombre.trim(),
    slug: datos.slug.trim(),
    categoria_id: Number(datos.categoria_id),
    descripcion_corta: datos.descripcion_corta.trim(),
    descripcion: datos.descripcion.trim(),
    disponible_desde: datos.disponible_desde || null,
    disponible_hasta: datos.disponible_hasta || null,
    activo: datos.activo,
    es_destacado: datos.es_destacado,
  };
}

/** True si la variante del formulario difiere de la guardada. */
export function varianteCambio(variante: DatosFormularioVariante, guardada: VariantePanel | undefined) {
  if (!guardada) return true;
  const actual = varianteAApi(variante);
  const original = varianteAApi(varianteDesde(guardada));
  return JSON.stringify(actual) !== JSON.stringify(original);
}

/** Convierte { variantes: [{ precio: [...] }] } en { "variantes.0.precio": "..." }. */
export function aplanarErrores(campos: unknown, prefijo = ""): Record<string, string> {
  if (Array.isArray(campos) && campos.every((m) => typeof m === "string")) {
    return { [prefijo]: campos.join(" ") };
  }
  if (Array.isArray(campos)) {
    return Object.assign({}, ...campos.map((valor, indice) => aplanarErrores(valor, `${prefijo}${prefijo ? "." : ""}${indice}`)));
  }
  if (campos && typeof campos === "object") {
    return Object.assign(
      {},
      ...Object.entries(campos).map(([clave, valor]) => aplanarErrores(valor, `${prefijo}${prefijo ? "." : ""}${clave}`)),
    );
  }
  return {};
}
