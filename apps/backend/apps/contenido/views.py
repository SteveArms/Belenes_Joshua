from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.contenido import services
from apps.contenido.serializers import ContenidoNosotrosSerializer


class NosotrosView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        contenido = services.obtener_pagina_nosotros()
        if contenido is None:
            raise NotFound("La página Nosotros todavía no tiene contenido.")
        return Response(ContenidoNosotrosSerializer(contenido).data)
