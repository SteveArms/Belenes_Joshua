from dataclasses import asdict

from django.conf import settings
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auditoria import services as auditoria
from apps.usuarios import cookies, services
from apps.usuarios.csrf import validar_csrf
from apps.usuarios.exceptions import DemasiadosIntentos, SesionInvalida
from apps.usuarios.serializers import (
    CambiarPasswordSerializer,
    DireccionSerializer,
    LoginSerializer,
    PerfilSerializer,
    RegistroSerializer,
    UsuarioSerializer,
)
from apps.usuarios.throttles import (
    CambiarPasswordThrottle,
    LoginEmailThrottle,
    LoginIPThrottle,
    LoginPersonalHoraThrottle,
    LoginPersonalMinutoThrottle,
    RegistroIPThrottle,
)


def _datos_usuario(usuario):
    """Datos públicos del usuario más su acceso al panel (es_personal, roles y capacidades)."""
    datos = UsuarioSerializer(usuario).data
    datos.update(asdict(services.obtener_acceso(usuario)))
    return datos


def _refresh_de_la_cookie(request):
    return request.COOKIES.get(settings.AUTH_COOKIES["REFRESH_NOMBRE"])


class _ConLimiteDeIntentos:
    def throttled(self, request, wait):
        raise DemasiadosIntentos(wait)


class _SinSesion(APIView):
    # Sin autenticación para que una cookie "access" caducada no bloquee estas rutas.
    # El CSRF se valida igual: login y registro crean sesión, y refresh y logout usan
    # la cookie de refresh.
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def initial(self, request, *args, **kwargs):
        validar_csrf(request)
        super().initial(request, *args, **kwargs)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CSRFView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        # También va en el JSON por si el frontend vive en otro dominio y no puede leer la cookie.
        return Response({"csrftoken": get_token(request)})


class LoginView(_ConLimiteDeIntentos, _SinSesion):
    throttle_classes = (
        LoginIPThrottle,
        LoginEmailThrottle,
        LoginPersonalMinutoThrottle,
        LoginPersonalHoraThrottle,
    )

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = services.autenticar_usuario(request=request, **serializer.validated_data)
        tokens = services.generar_tokens(usuario)
        services.registrar_inicio_sesion(usuario, ip=auditoria.ip_de(request))
        respuesta = Response(_datos_usuario(usuario))
        return cookies.establecer(respuesta, tokens)


class RegistroView(_ConLimiteDeIntentos, _SinSesion):
    throttle_classes = (RegistroIPThrottle,)

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = services.registrar_usuario(**serializer.validated_data)
        tokens = services.generar_tokens(usuario)
        respuesta = Response(_datos_usuario(usuario), status=status.HTTP_201_CREATED)
        return cookies.establecer(respuesta, tokens)


class TokenRefreshView(_SinSesion):
    def post(self, request):
        try:
            tokens = services.rotar_tokens(_refresh_de_la_cookie(request))
        except SesionInvalida as error:
            respuesta = Response(
                {"error": error.default_code, "detalle": str(error.detail)},
                status=error.status_code,
            )
            return cookies.eliminar(respuesta)
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        return cookies.establecer(respuesta, tokens)


class LogoutView(_SinSesion):
    def post(self, request):
        services.revocar_refresh(_refresh_de_la_cookie(request))
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        return cookies.eliminar(respuesta)


class YoView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        return Response(_datos_usuario(request.user))


class PerfilView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        return Response(PerfilSerializer(request.user).data)

    def patch(self, request):
        serializer = PerfilSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        usuario = services.actualizar_perfil(request.user, serializer.validated_data)
        return Response(PerfilSerializer(usuario).data)


class CambiarPasswordView(_ConLimiteDeIntentos, APIView):
    permission_classes = (IsAuthenticated,)
    throttle_classes = (CambiarPasswordThrottle,)

    def post(self, request):
        serializer = CambiarPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = services.cambiar_password(request.user, **serializer.validated_data)
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        return cookies.establecer(respuesta, tokens)


class DireccionViewSet(viewsets.ModelViewSet):
    serializer_class = DireccionSerializer
    permission_classes = (IsAuthenticated,)
    pagination_class = None

    def get_queryset(self):
        return services.listar_direcciones(self.request.user.pk)

    def perform_create(self, serializer):
        serializer.instance = services.crear_direccion(
            self.request.user.pk, serializer.validated_data
        )

    def perform_update(self, serializer):
        serializer.instance = services.actualizar_direccion(
            self.request.user.pk, serializer.instance.pk, serializer.validated_data
        )

    def perform_destroy(self, instance):
        services.eliminar_direccion(self.request.user.pk, instance.pk)
