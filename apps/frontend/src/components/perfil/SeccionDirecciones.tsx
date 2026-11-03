"use client";

import { useCallback, useEffect, useState } from "react";

import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Dialogo } from "@/components/ui/Dialogo";
import { IconoCargando, IconoCasa, IconoMas } from "@/components/ui/Iconos";
import { useToast } from "@/components/ui/Toast";
import { ErrorApi, usuarios } from "@/lib/api";
import type { DatosFormularioDireccion } from "@/lib/validacion/usuarios";
import type { Direccion } from "@/types/usuario";

import { EncabezadoSeccion } from "./EncabezadoSeccion";
import { FormularioDireccion } from "./FormularioDireccion";
import { TarjetaDireccion } from "./TarjetaDireccion";

type Edicion = { tipo: "crear" } | { tipo: "editar"; direccion: Direccion } | null;

function mensajeDeError(error: unknown) {
  return error instanceof ErrorApi
    ? error.detalle
    : "No se pudo completar la acción. Inténtalo de nuevo en unos minutos.";
}

export function SeccionDirecciones() {
  const toast = useToast();
  const [direcciones, setDirecciones] = useState<Direccion[] | null>(null);
  const [errorCarga, setErrorCarga] = useState<string | null>(null);
  const [edicion, setEdicion] = useState<Edicion>(null);
  const [aEliminar, setAEliminar] = useState<Direccion | null>(null);
  const [eliminando, setEliminando] = useState(false);
  const [marcandoId, setMarcandoId] = useState<number | null>(null);

  const cargar = useCallback(async () => {
    try {
      setDirecciones(await usuarios.listarDirecciones());
      setErrorCarga(null);
    } catch (error) {
      setErrorCarga(mensajeDeError(error));
    }
  }, []);

  useEffect(() => {
    let activo = true;
    usuarios
      .listarDirecciones()
      .then((lista) => activo && setDirecciones(lista))
      .catch((error) => activo && setErrorCarga(mensajeDeError(error)));
    return () => {
      activo = false;
    };
  }, []);

  async function guardar(datos: DatosFormularioDireccion) {
    if (edicion?.tipo === "editar") {
      await usuarios.actualizarDireccion(edicion.direccion.id, datos);
      toast.exito("Dirección guardada.");
    } else {
      await usuarios.crearDireccion(datos);
      toast.exito("Dirección agregada.");
    }
    setEdicion(null);
    await cargar();
  }

  async function marcarPrincipal(direccion: Direccion) {
    setMarcandoId(direccion.id);
    try {
      await usuarios.marcarDireccionPrincipal(direccion.id);
      await cargar();
      toast.exito("Dirección principal actualizada.");
    } catch (error) {
      toast.error(mensajeDeError(error));
    } finally {
      setMarcandoId(null);
    }
  }

  async function eliminar() {
    if (!aEliminar || eliminando) return;
    setEliminando(true);
    try {
      await usuarios.eliminarDireccion(aEliminar.id);
      setAEliminar(null);
      await cargar();
      toast.exito("Dirección eliminada.");
    } catch (error) {
      toast.error(mensajeDeError(error));
    } finally {
      setEliminando(false);
    }
  }

  const sinDirecciones = direcciones?.length === 0;

  return (
    <section aria-labelledby="titulo-direcciones" id="direcciones" className="scroll-mt-6">
      <EncabezadoSeccion
        id="titulo-direcciones"
        antetitulo="Santuarios de destino"
        titulo="Libreta de direcciones"
        accion={
          direcciones && !sinDirecciones ? (
            <Button variante="secundario" onClick={() => setEdicion({ tipo: "crear" })}>
              <IconoMas tamano={18} />
              Agregar dirección
            </Button>
          ) : null
        }
      />

      <div className="mt-5" aria-busy={direcciones === null && !errorCarga}>
        {errorCarga ? (
          <Card className="flex flex-col items-start gap-4">
            <p role="alert" className="text-pretty text-peligro">
              No se pudieron cargar tus direcciones. {errorCarga}
            </p>
            <Button variante="outline" onClick={cargar}>
              Reintentar
            </Button>
          </Card>
        ) : direcciones === null ? (
          <Card className="flex items-center gap-3 text-tinta">
            <IconoCargando tamano={18} />
            Cargando direcciones…
          </Card>
        ) : sinDirecciones ? (
          <Card className="flex flex-col items-center px-6 py-10 text-center">
            <span className="inline-flex size-14 items-center justify-center rounded-lg bg-crema text-dorado-oscuro">
              <IconoCasa tamano={28} />
            </span>
            <p className="mt-4 font-serif text-xl font-bold text-marino-oscuro">
              Aún no tienes direcciones guardadas
            </p>
            <p className="mt-2 max-w-sm text-sm text-pretty text-tinta">
              Guarda dónde quieres recibir tus piezas para no escribirlo en cada compra.
            </p>
            <Button className="mt-6" onClick={() => setEdicion({ tipo: "crear" })}>
              <IconoMas tamano={18} />
              Agregar dirección
            </Button>
          </Card>
        ) : (
          <ul className="grid gap-4 md:grid-cols-2">
            {direcciones.map((direccion) => (
              <li key={direccion.id}>
                <TarjetaDireccion
                  direccion={direccion}
                  marcando={marcandoId === direccion.id}
                  alEditar={() => setEdicion({ tipo: "editar", direccion })}
                  alEliminar={() => setAEliminar(direccion)}
                  alMarcarPrincipal={() => marcarPrincipal(direccion)}
                />
              </li>
            ))}
          </ul>
        )}
      </div>

      <Dialogo
        abierto={edicion !== null}
        alCerrar={() => setEdicion(null)}
        titulo={edicion?.tipo === "editar" ? "Editar dirección" : "Agregar dirección"}
      >
        {edicion && (
          <FormularioDireccion
            key={edicion.tipo === "editar" ? edicion.direccion.id : "nueva"}
            inicial={edicion.tipo === "editar" ? edicion.direccion : undefined}
            principalPorDefecto={sinDirecciones}
            alGuardar={guardar}
            alCancelar={() => setEdicion(null)}
          />
        )}
      </Dialogo>

      <Dialogo
        abierto={aEliminar !== null}
        alCerrar={() => setAEliminar(null)}
        titulo={aEliminar ? `¿Eliminar «${aEliminar.direccion}»?` : "Eliminar dirección"}
        descripcion="Se borrará de tu libreta de direcciones y no se puede deshacer."
      >
        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <Button variante="outline" data-autofocus onClick={() => setAEliminar(null)}>
            Cancelar
          </Button>
          <Button
            variante="peligro"
            aria-disabled={eliminando || undefined}
            onClick={eliminar}
          >
            Eliminar dirección
            {eliminando && <IconoCargando tamano={16} />}
          </Button>
        </div>
      </Dialogo>
    </section>
  );
}
