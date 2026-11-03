from rest_framework import status
from rest_framework.exceptions import APIException


class CredencialesInvalidas(APIException):
    # Mensaje genérico a propósito: no revela si el email está registrado.
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "credenciales_invalidas"
    default_detail = "El email o la contraseña no son correctos."


class SesionInvalida(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "sesion_invalida"
    default_detail = "La sesión expiró o no es válida. Inicia sesión de nuevo."
