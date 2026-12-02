import type { DatosMensajeContacto, RespuestaMensajeContacto } from "@/types/contacto";

import { api } from "./cliente";
import { asegurarCsrf } from "./usuarios";

export async function enviarMensaje(datos: DatosMensajeContacto) {
  await asegurarCsrf();
  return api.post<RespuestaMensajeContacto>("contacto/mensajes/", datos, {
    redirigirAlLogin: false,
  });
}
