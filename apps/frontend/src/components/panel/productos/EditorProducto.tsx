"use client";

import { useParams } from "next/navigation";

import { useAuth } from "@/components/auth/AuthProvider";
import { ErrorApi } from "@/lib/api";
import { catalogo as api } from "@/lib/api/panel";
import { tieneCapacidad } from "@/lib/panel/acceso";
import { mensajeDeError } from "@/lib/panel/formato";
import { useConsulta } from "@/lib/panel/useConsulta";

import { EstadoError } from "../EstadoError";
import { FormularioProducto } from "./FormularioProducto";

function Esqueleto() {
  return (
    <div role="status" aria-label="Cargando el producto" className="flex flex-col gap-8">
      {["h-24", "h-[36rem]", "h-64", "h-80"].map((alto, indice) => (
        <span key={indice} className={`block rounded-lg bg-blanco shadow-tarjeta motion-safe:animate-pulse ${alto}`} />
      ))}
    </div>
  );
}

/** Carga el producto (si hay id) y las categorías, y muestra el formulario. */
export function EditorProducto() {
  const params = useParams<{ id?: string }>();
  const id = params.id ? Number(params.id) : null;
  const { usuario } = useAuth();
  const soloLectura = !tieneCapacidad(usuario?.capacidades, "catalogo.gestionar");

  const categorias = useConsulta("categorias", (signal) => api.listarCategorias({ signal }));
  const producto = useConsulta(id === null ? null : `producto:${id}`, (signal) =>
    api.obtenerProducto(id as number, { signal }),
  );

  const error = producto.error ?? categorias.error;
  if (error) {
    const noExiste = error instanceof ErrorApi && error.estadoHttp === 404;
    return noExiste ? (
      <EstadoError mensaje="No encontramos este producto. Puede que el enlace esté mal escrito." />
    ) : (
      <EstadoError
        mensaje={mensajeDeError(error, "No se pudo cargar el producto.")}
        alReintentar={() => {
          producto.recargar();
          categorias.recargar();
        }}
      />
    );
  }
  if (!categorias.ultimos || (id !== null && !producto.datos)) return <Esqueleto />;

  return (
    <FormularioProducto
      key={id ?? "nuevo"}
      producto={producto.datos}
      categorias={categorias.ultimos}
      alCrearCategoria={categorias.recargar}
      soloLectura={soloLectura}
    />
  );
}
