from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.carrito import cookies, services
from apps.carrito.excepciones import (
    CantidadInvalida,
    CarritoError,
    ItemNoEncontrado,
    StockInsuficiente,
)
from apps.carrito.models import CANTIDAD_MAXIMA
from apps.carrito.serializers import (
    ActualizarCantidadSerializer,
    AgregarItemSerializer,
    ResumenCarritoSerializer,
)
from apps.carrito.throttles import EscrituraCarritoThrottle
from apps.inventario.excepciones import InventarioError
from apps.usuarios.csrf import validar_csrf

LEER = "leer"
MODIFICAR = "modificar"
CREAR = "crear"
BORRAR_COOKIE = object()


def _cuerpo_error(error):
    cuerpo = {"error": error.codigo, "detalle": str(error)}
    if isinstance(error, StockInsuficiente):
        disponible = max(error.disponible, 0)
        cuerpo["detalle"] = (
            f"Solo quedan {disponible} unidades disponibles de este producto."
            if disponible
            else "Este producto ya no tiene unidades disponibles."
        )
        cuerpo["cantidad_maxima"] = min(disponible, CANTIDAD_MAXIMA)
    elif isinstance(error, CantidadInvalida):
        cuerpo["detalle"] = f"La cantidad debe estar entre 1 y {error.maximo}."
        cuerpo["cantidad_maxima"] = error.maximo
    return cuerpo


class _CarritoView(APIView):
    """Resuelve el carrito de la petición: el del usuario autenticado o el de la cookie."""

    permission_classes = (AllowAny,)
    throttle_classes = (EscrituraCarritoThrottle,)

    def initial(self, request, *args, **kwargs):
        self._cookie = None
        # La autenticación JWT ya exige CSRF con sesión; aquí también para invitados.
        validar_csrf(request)
        super().initial(request, *args, **kwargs)

    def carrito(self, modo=LEER):
        token = cookies.leer_token(self.request)
        usuario = self.request.user

        if usuario.is_authenticated:
            if token:
                self._cookie = BORRAR_COOKIE
                return services.fusionar_carritos(token, usuario.pk)
            if modo == CREAR:
                return services.obtener_o_crear_carrito(usuario_id=usuario.pk)
            return services.obtener_carrito(usuario_id=usuario.pk)

        existente = services.obtener_carrito(token_invitado=token)
        if modo == LEER or (modo == MODIFICAR and existente is None):
            return existente
        # Al escribir se reactiva el abandonado y se renueva la cookie.
        carrito = services.obtener_o_crear_carrito(token_invitado=token)
        self._cookie = carrito.token_invitado
        return carrito

    def resumen(self, carrito, estado=status.HTTP_200_OK):
        datos = ResumenCarritoSerializer(services.obtener_resumen(carrito)).data
        return Response(datos, status=estado)

    def handle_exception(self, exc):
        if isinstance(exc, (CarritoError, InventarioError)):
            return Response(_cuerpo_error(exc), status=exc.estado_http)
        return super().handle_exception(exc)

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        cookie = getattr(self, "_cookie", None)
        if cookie is BORRAR_COOKIE:
            cookies.eliminar(response)
        elif cookie:
            cookies.establecer(response, cookie)
        return response


def _validar(serializer_class, datos):
    serializer = serializer_class(data=datos)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class CarritoView(_CarritoView):
    http_method_names = ("get", "delete", "head", "options")

    def get(self, request):
        return self.resumen(self.carrito())

    def delete(self, request):
        carrito = self.carrito(MODIFICAR)
        if carrito:
            services.vaciar_carrito(carrito)
        return self.resumen(carrito)


class ItemsView(_CarritoView):
    http_method_names = ("post", "options")

    def post(self, request):
        datos = _validar(AgregarItemSerializer, request.data)
        carrito = self.carrito(CREAR)
        services.agregar_item(carrito, datos["variante_id"], datos["cantidad"])
        return self.resumen(carrito, status.HTTP_201_CREATED)


class ItemView(_CarritoView):
    http_method_names = ("patch", "delete", "options")

    def _carrito_con_item(self, item_id):
        carrito = self.carrito(MODIFICAR)
        if carrito is None:
            raise ItemNoEncontrado(item_id)
        return carrito

    def patch(self, request, item_id):
        cantidad = _validar(ActualizarCantidadSerializer, request.data)["cantidad"]
        carrito = self._carrito_con_item(item_id)
        services.actualizar_cantidad(carrito, item_id, cantidad)
        return self.resumen(carrito)

    def delete(self, request, item_id):
        carrito = self._carrito_con_item(item_id)
        services.eliminar_item(carrito, item_id)
        return self.resumen(carrito)
