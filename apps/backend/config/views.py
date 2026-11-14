from django.db import DatabaseError, connection
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def health(request):
    """Comprueba que la API responde y que la base de datos es accesible."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return Response(
            {
                "error": "base_de_datos_no_disponible",
                "detalle": "No se pudo conectar a la base de datos.",
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response({"estado": "ok"})
