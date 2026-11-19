from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.carrito import cookies as cookies_carrito
from apps.carrito import services as carrito
from apps.carrito.excepciones import CarritoError, CarritoNoValido, CarritoVacio
from apps.facturacion import services
from apps.facturacion.excepciones import (
    DatosPedidoInvalidos,
    FacturacionError,
    StockInsuficientePedido,
    WhatsappNoConfigurado,
)
from apps.facturacion.serializers import (
    ConfiguracionPublicaSerializer,
    CotizacionSerializer,
    CrearPedidoSerializer,
    PedidoSerializer,
    ResumenPedidoSerializer,
)
from apps.facturacion.throttles import CrearPedidoHoraThrottle, CrearPedidoMinutoThrottle
from apps.inventario.excepciones import InventarioError
from apps.usuarios.csrf import validar_csrf

CARRITO_CON_PROBLEMAS = "carrito_con_problemas"


def _cuerpo_error(error):
    cuerpo = {"error": error.codigo, "detalle": str(error)}
    if isinstance(error, DatosPedidoInvalidos):
        cuerpo["campos"] = error.campos
    elif isinstance(error, StockInsuficientePedido):
        cuerpo["faltantes"] = error.faltantes
    elif isinstance(error, CarritoNoValido) and not isinstance(error, CarritoVacio):
        cuerpo["error"] = CARRITO_CON_PROBLEMAS
        cuerpo["problemas"] = error.problemas
    return cuerpo


def _detalle(pedido, **extra):
    try:
        enlace = services.generar_enlace_whatsapp(pedido)
    except WhatsappNoConfigurado:
        enlace = None
    return {**PedidoSerializer(pedido).data, **extra, "enlace_whatsapp": enlace}


class _ErroresDeNegocio:
    def handle_exception(self, exc):
        if isinstance(exc, (FacturacionError, CarritoError, InventarioError)):
            return Response(_cuerpo_error(exc), status=exc.estado_http)
        return super().handle_exception(exc)


class ConfiguracionView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        return Response(ConfiguracionPublicaSerializer(services.obtener_configuracion()).data)


class CotizacionView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request):
        if request.user.is_authenticated:
            carrito_actual = carrito.obtener_carrito(usuario_id=request.user.pk)
        else:
            token = cookies_carrito.leer_token(request)
            carrito_actual = carrito.obtener_carrito(token_invitado=token)
        return Response(CotizacionSerializer(services.cotizar_carrito(carrito_actual)).data)


class PedidosView(_ErroresDeNegocio, APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (CrearPedidoMinutoThrottle, CrearPedidoHoraThrottle)
    http_method_names = ("post", "options")

    def initial(self, request, *args, **kwargs):
        validar_csrf(request)
        super().initial(request, *args, **kwargs)

    def post(self, request):
        serializer = CrearPedidoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = dict(serializer.validated_data)
        metodo = datos.pop("metodo_entrega")

        usuario_id = request.user.pk if request.user.is_authenticated else None
        token = cookies_carrito.leer_token(request)
        carrito_actual = carrito.obtener_carrito_para_checkout(usuario_id, token)
        pedido = services.crear_pedido(carrito_actual, datos, metodo, usuario_id)

        respuesta = Response(
            _detalle(pedido, token_acceso=str(pedido.token_acceso)),
            status=status.HTTP_201_CREATED,
        )
        if token:
            cookies_carrito.eliminar(respuesta)
        return respuesta


class PedidoPorTokenView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request, codigo):
        pedido = services.obtener_pedido_por_codigo_y_token(codigo, request.query_params.get("t"))
        if pedido is None:
            raise NotFound("No encontramos un pedido con ese código y enlace.")
        return Response(_detalle(pedido))


class MisPedidosView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ResumenPedidoSerializer

    def get_queryset(self):
        return services.listar_pedidos_de_usuario(self.request.user.pk)


class MiPedidoView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request, codigo):
        pedido = services.obtener_pedido_de_usuario(request.user.pk, codigo)
        if pedido is None:
            raise NotFound("No encontramos ese pedido en tu cuenta.")
        return Response(_detalle(pedido))
