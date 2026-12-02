from rest_framework.exceptions import Throttled


class ContactoError(Exception):
    codigo = "error_de_contacto"
    estado_http = 400


class DatosMensajeInvalidos(ContactoError):
    codigo = "datos_invalidos"

    def __init__(self, campos):
        self.campos = campos
        super().__init__("Revisa los datos enviados.")


class EstadoInvalido(ContactoError):
    codigo = "estado_invalido"

    def __init__(self, estado):
        self.estado = estado
        super().__init__(f"'{estado}' no es un estado válido para un mensaje.")


class DemasiadosMensajes(Throttled):
    default_code = "demasiados_mensajes"

    def __init__(self, wait=None):
        minutos = max(1, round((wait or 60) / 60))
        plazo = "1 minuto" if minutos == 1 else f"{minutos} minutos"
        super().__init__(
            wait=wait,
            detail=f"Ya nos enviaste varios mensajes. Vuelve a intentarlo en {plazo}.",
        )
