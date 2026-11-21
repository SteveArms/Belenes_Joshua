"use client";

import { useState } from "react";

import { Input } from "@/components/ui/Input";
import { ErrorApi } from "@/lib/api";
import { catalogo as api } from "@/lib/api/panel";
import { mensajeDeError } from "@/lib/panel/formato";
import type { CategoriaPanel } from "@/types/panel";

import { ModalConfirmacion } from "../ModalConfirmacion";
import { CampoSelect } from "./Campos";

interface PropsModalCategoria {
  abierto: boolean;
  principales: CategoriaPanel[];
  alCerrar: () => void;
  alCrear: (categoria: CategoriaPanel) => void;
}

/** Crea una categoría sin salir del formulario del producto. */
export function ModalCategoria({ abierto, principales, alCerrar, alCrear }: PropsModalCategoria) {
  const [nombre, setNombre] = useState("");
  const [padre, setPadre] = useState("");
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [enviando, setEnviando] = useState(false);

  function cerrar() {
    setNombre("");
    setPadre("");
    setErrores({});
    alCerrar();
  }

  async function crear() {
    if (!nombre.trim()) {
      setErrores({ nombre: "Escribe el nombre de la categoría." });
      return;
    }
    setEnviando(true);
    setErrores({});
    try {
      const categoria = await api.crearCategoria({
        nombre: nombre.trim(),
        padre_id: padre ? Number(padre) : null,
      });
      alCrear(categoria);
      cerrar();
    } catch (error) {
      if (error instanceof ErrorApi && Object.keys(error.campos).length) {
        setErrores(Object.fromEntries(Object.entries(error.campos).map(([campo, m]) => [campo, m.join(" ")])));
      } else {
        setErrores({ general: mensajeDeError(error, "No se pudo crear la categoría.") });
      }
    } finally {
      setEnviando(false);
    }
  }

  return (
    <ModalConfirmacion
      abierto={abierto}
      alCerrar={cerrar}
      alConfirmar={crear}
      titulo="Nueva categoría"
      descripcion="Queda activa y disponible para este y otros productos."
      textoConfirmar="Crear categoría"
      textoCancelar="Cancelar"
      procesando={enviando}
    >
      <Input
        etiqueta="Nombre"
        variante="relleno"
        etiquetaMayusculas
        value={nombre}
        onChange={(evento) => setNombre(evento.target.value)}
        maxLength={100}
        placeholder="Casas para villa"
        error={errores.nombre}
        data-autofocus
      />
      <CampoSelect
        etiqueta="Dentro de"
        value={padre}
        onChange={(evento) => setPadre(evento.target.value)}
        error={errores.padre_id}
        ayuda="Solo hay dos niveles: una subcategoría va dentro de una categoría principal."
      >
        <option value="">Ninguna (categoría principal)</option>
        {principales.map((categoria) => (
          <option key={categoria.id} value={categoria.id}>
            {categoria.nombre}
          </option>
        ))}
      </CampoSelect>
      {(errores.general || errores.non_field_errors) && (
        <p role="alert" className="rounded-sm bg-peligro-suave px-4 py-3 text-sm text-peligro">
          {errores.general ?? errores.non_field_errors}
        </p>
      )}
    </ModalConfirmacion>
  );
}
