from rest_framework import status
from rest_framework.exceptions import APIException, Throttled


class CredencialesInvalidas(APIException):
    # Mensaje genérico a propósito: no revela si el email está registrado.
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "credenciales_invalidas"
    default_detail = "El email o la contraseña no son correctos."


class SesionInvalida(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "sesion_invalida"
    default_detail = "La sesión expiró o no es válida. Inicia sesión de nuevo."


class DemasiadosIntentos(Throttled):
    default_code = "demasiados_intentos"

    def __init__(self, wait=None):
        segundos = max(1, round(wait)) if wait is not None else None
        detalle = "Demasiados intentos de inicio de sesión. "
        detalle += (
            f"Vuelve a intentarlo en {segundos} segundos." if segundos else "Vuelve a intentarlo más tarde."
        )
        super().__init__(wait=wait, detail=detalle)
