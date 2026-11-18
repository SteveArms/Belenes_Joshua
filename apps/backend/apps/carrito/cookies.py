"""Cookie httpOnly del carrito de invitado. Es una responsabilidad HTTP, no de services.py."""

import uuid
from datetime import timedelta

from django.conf import settings

NOMBRE = "carrito_id"
RUTA = "/api/carrito/"
DURACION = timedelta(days=30)


def leer_token(request):
    try:
        return uuid.UUID(request.COOKIES.get(NOMBRE, ""))
    except ValueError:
        return None


def establecer(response, token):
    response.set_cookie(
        NOMBRE,
        str(token),
        max_age=int(DURACION.total_seconds()),
        path=RUTA,
        httponly=True,
        samesite="Lax",
        secure=not settings.DEBUG,
    )


def eliminar(response):
    response.delete_cookie(NOMBRE, path=RUTA, samesite="Lax")
