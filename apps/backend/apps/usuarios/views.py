from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.usuarios import services
from apps.usuarios.exceptions import DemasiadosIntentos, SesionInvalida
from apps.usuarios.serializers import LoginSerializer, UsuarioSerializer
from apps.usuarios.throttles import LoginEmailThrottle, LoginIPThrottle


def _refresh_de_la_cookie(request):
    return request.COOKIES.get(settings.AUTH_COOKIES["REFRESH_NOMBRE"])


class LoginView(APIView):
    # Sin autenticación para que una cookie "access" caducada no bloquee el login.
    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (LoginIPThrottle, LoginEmailThrottle)

    def throttled(self, request, wait):
        raise DemasiadosIntentos(wait)

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = services.autenticar_usuario(request=request, **serializer.validated_data)
        tokens = services.generar_tokens(usuario)
        respuesta = Response(UsuarioSerializer(usuario).data)
        return services.establecer_cookies_auth(respuesta, tokens)


class TokenRefreshView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def post(self, request):
        try:
            tokens = services.rotar_tokens(_refresh_de_la_cookie(request))
        except SesionInvalida as error:
            respuesta = Response(
                {"error": error.default_code, "detalle": str(error.detail)},
                status=error.status_code,
            )
            return services.eliminar_cookies_auth(respuesta)
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        return services.establecer_cookies_auth(respuesta, tokens)


class LogoutView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def post(self, request):
        services.revocar_refresh(_refresh_de_la_cookie(request))
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        return services.eliminar_cookies_auth(respuesta)


class YoView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)
