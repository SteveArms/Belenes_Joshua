"""Cookies httpOnly de sesión. Es una responsabilidad HTTP, por eso vive fuera de services.py."""

from django.conf import settings
from rest_framework_simplejwt.settings import api_settings as jwt_settings


def _opciones_cookie(path, duracion):
    opciones = settings.AUTH_COOKIES
    return {
        "max_age": int(duracion.total_seconds()),
        "path": path,
        "httponly": opciones["HTTPONLY"],
        "samesite": opciones["SAMESITE"],
        "secure": opciones["SECURE"],
    }


def establecer(response, tokens):
    opciones = settings.AUTH_COOKIES
    response.set_cookie(
        opciones["ACCESS_NOMBRE"],
        tokens["access"],
        **_opciones_cookie(opciones["ACCESS_PATH"], jwt_settings.ACCESS_TOKEN_LIFETIME),
    )
    response.set_cookie(
        opciones["REFRESH_NOMBRE"],
        tokens["refresh"],
        **_opciones_cookie(opciones["REFRESH_PATH"], jwt_settings.REFRESH_TOKEN_LIFETIME),
    )
    response.set_cookie(
        opciones["SESION_NOMBRE"],
        "1",
        **_opciones_cookie(opciones["SESION_PATH"], jwt_settings.REFRESH_TOKEN_LIFETIME),
    )
    return response


def eliminar(response):
    # El navegador solo borra la cookie si el path coincide con el de su creación.
    opciones = settings.AUTH_COOKIES
    response.delete_cookie(
        opciones["ACCESS_NOMBRE"], path=opciones["ACCESS_PATH"], samesite=opciones["SAMESITE"]
    )
    response.delete_cookie(
        opciones["REFRESH_NOMBRE"], path=opciones["REFRESH_PATH"], samesite=opciones["SAMESITE"]
    )
    response.delete_cookie(
        opciones["SESION_NOMBRE"], path=opciones["SESION_PATH"], samesite=opciones["SAMESITE"]
    )
    return response
