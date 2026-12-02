from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditoria.services import ip_de
from apps.contacto import services
from apps.contacto.excepciones import ContactoError, DatosMensajeInvalidos, DemasiadosMensajes
from apps.contacto.serializers import CrearMensajeSerializer
from apps.contacto.throttles import MensajeContactoIPThrottle
from apps.usuarios.authentication import CookieJWTAuthentication
from apps.usuarios.csrf import validar_csrf

RECIBIDO = {"detalle": "Recibimos tu mensaje. Te responderemos pronto."}
CAMPO_TRAMPA = "sitio_web"


class _SesionOpcional(CookieJWTAuthentication):
    """Una sesión vencida no impide escribir: el mensaje se guarda como anónimo."""

    def authenticate(self, request):
        try:
            return super().authenticate(request)
        except AuthenticationFailed:
            return None


class MensajesView(APIView):
    authentication_classes = (_SesionOpcional,)
    permission_classes = (AllowAny,)
    throttle_classes = (MensajeContactoIPThrottle,)
    http_method_names = ("post", "options")

    def initial(self, request, *args, **kwargs):
        validar_csrf(request)
        super().initial(request, *args, **kwargs)

    def throttled(self, request, wait):
        raise DemasiadosMensajes(wait)

    def handle_exception(self, exc):
        if isinstance(exc, ContactoError):
            cuerpo = {"error": exc.codigo, "detalle": str(exc)}
            if isinstance(exc, DatosMensajeInvalidos):
                cuerpo["campos"] = exc.campos
            return Response(cuerpo, status=exc.estado_http)
        return super().handle_exception(exc)

    def post(self, request):
        if hasattr(request.data, "get") and request.data.get(CAMPO_TRAMPA):
            return Response(RECIBIDO, status=status.HTTP_201_CREATED)
        serializer = CrearMensajeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario_id = request.user.pk if request.user.is_authenticated else None
        services.crear_mensaje(serializer.validated_data, usuario_id, ip_de(request))
        return Response(RECIBIDO, status=status.HTTP_201_CREATED)
