export const ASUNTO_RESPUESTA = "Re: tu consulta a Belenes Joshua";

/** Enlace para responder por correo con el asunto ya escrito. */
export function enlaceRespuestaCorreo(email: string) {
  return `mailto:${encodeURIComponent(email).replace("%40", "@")}?subject=${encodeURIComponent(ASUNTO_RESPUESTA)}`;
}
