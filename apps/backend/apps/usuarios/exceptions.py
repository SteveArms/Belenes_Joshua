from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, Throttled


class CredencialesInvalidas(APIException):
    # Mensaje genérico a propósito: no revela si el email está registrado.
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "credenciales_invalidas"
    default_detail = "El email o la contraseña no son correctos."


class SesionInvalida(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "sesion_invalida"
    default_detail = "La sesión expiró o no es válida. Inicia sesión de nuevo."


class PasswordActualIncorrecta(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "password_actual_incorrecta"
    default_detail = "La contraseña actual no es correcta."


class DireccionNoEncontrada(NotFound):
    default_code = "direccion_no_encontrada"
    default_detail = "La dirección no existe."


class DemasiadosIntentos(Throttled):
    default_code = "demasiados_intentos"

    def __init__(self, wait=None):
        if wait is None:
            detalle = "Demasiados intentos. Vuelve a intentarlo más tarde."
        else:
            detalle = f"Demasiados intentos. Vuelve a intentarlo en {max(1, round(wait))} segundos."
        super().__init__(wait=wait, detail=detalle)


class CSRFInvalido(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_code = "csrf_invalido"
    default_detail = "Falta el token CSRF o no es válido. Pídelo en /api/usuarios/csrf/."


class SinPermiso(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_code = "sin_permiso"
    default_detail = "No tienes permiso para realizar esta acción."


class RolInvalido(ValueError):
    pass


class UsuarioNoEncontrado(LookupError):
    pass
