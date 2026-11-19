import re
import uuid
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import quote

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.carrito import services as carrito_services
from apps.catalogo import services as catalogo
from apps.facturacion.excepciones import (
    DatosPedidoInvalidos,
    LimitePedidosPendientes,
    MotivoObligatorio,
    StockInsuficientePedido,
    TransicionInvalida,
    WhatsappNoConfigurado,
)
from apps.facturacion.models import (
    CAMPOS_ENVIO,
    CLAVE_CACHE_CONFIGURACION,
    ConfiguracionTienda,
    CorrelativoPedido,
    EstadoPedido,
    HistorialEstadoPedido,
    LineaPedido,
    MetodoEntrega,
    Pedido,
)
from apps.inventario import services as inventario
from apps.inventario.excepciones import ReservaInvalida, StockInsuficiente

SEGUNDOS_CACHE_CONFIGURACION = 60 * 60
CAMPOS_CLIENTE = ("nombre_completo", "telefono", "email", "notas")
CODIGO_PAIS = "51"

TRANSICIONES = {
    EstadoPedido.PENDIENTE: (EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO),
    EstadoPedido.CONFIRMADO: (EstadoPedido.PAGADO, EstadoPedido.CANCELADO),
    EstadoPedido.PAGADO: (
        EstadoPedido.LISTO_PARA_RECOJO,
        EstadoPedido.ENVIADO,
        EstadoPedido.CANCELADO,
    ),
    EstadoPedido.LISTO_PARA_RECOJO: (EstadoPedido.ENTREGADO,),
    EstadoPedido.ENVIADO: (EstadoPedido.ENTREGADO,),
}
METODO_REQUERIDO = {
    EstadoPedido.LISTO_PARA_RECOJO: MetodoEntrega.RECOJO_LOCAL,
    EstadoPedido.ENVIADO: MetodoEntrega.ENVIO_DOMICILIO,
}


@dataclass(frozen=True)
class ResultadoVencimiento:
    codigos: tuple[str, ...]

    @property
    def cantidad(self):
        return len(self.codigos)


def obtener_configuracion():
    configuracion = cache.get(CLAVE_CACHE_CONFIGURACION)
    if configuracion is None:
        configuracion, _ = ConfiguracionTienda.objects.get_or_create(pk=1)
        cache.set(CLAVE_CACHE_CONFIGURACION, configuracion, SEGUNDOS_CACHE_CONFIGURACION)
    return configuracion


def _limpiar(texto):
    return (texto or "").strip()


def _normalizar_telefono(telefono):
    return re.sub(r"[\s-]", "", _limpiar(telefono))


def _items_de(pedido):
    return [(linea.variante_id, linea.cantidad) for linea in pedido.lineas.all()]


def _minutos_reserva(configuracion):
    return configuracion.horas_reserva * 60


def _registrar_cambio(pedido, anterior, nuevo, usuario_id=None, comentario=""):
    HistorialEstadoPedido.objects.create(
        pedido=pedido,
        estado_anterior=anterior,
        estado_nuevo=nuevo,
        usuario_id=usuario_id,
        comentario=comentario,
    )


def _armar_pedido(datos_cliente, metodo_entrega, usuario_id, items, configuracion):
    datos = {campo: _limpiar(datos_cliente.get(campo)) for campo in CAMPOS_CLIENTE}
    datos["telefono"] = _normalizar_telefono(datos["telefono"])
    if metodo_entrega == MetodoEntrega.ENVIO_DOMICILIO:
        datos.update({campo: _limpiar(datos_cliente.get(campo)) for campo in CAMPOS_ENVIO})
        costo_envio = configuracion.costo_envio_domicilio
    else:
        costo_envio = Decimal("0.00")
    subtotal = sum((item.precio_actual * item.cantidad for item in items), Decimal("0.00"))
    pedido = Pedido(
        usuario_id=usuario_id,
        metodo_entrega=metodo_entrega,
        subtotal=subtotal,
        costo_envio=costo_envio,
        total=subtotal + costo_envio,
        **datos,
    )
    try:
        pedido.full_clean(exclude=["codigo"])
    except ValidationError as error:
        raise DatosPedidoInvalidos(error.message_dict) from error
    return pedido


def _comprobar_limite(pedido, configuracion):
    pendientes = Q(telefono=pedido.telefono)
    if pedido.usuario_id is not None:
        pendientes |= Q(usuario_id=pedido.usuario_id)
    maximo = configuracion.max_pedidos_pendientes_por_telefono
    if Pedido.objects.filter(pendientes, estado=EstadoPedido.PENDIENTE).count() >= maximo:
        raise LimitePedidosPendientes(maximo)


def _reservar(items, referencia, configuracion):
    faltantes = inventario.verificar_stock(items)
    if not faltantes:
        try:
            return inventario.reservar_stock(items, referencia, _minutos_reserva(configuracion))
        except StockInsuficiente:
            faltantes = inventario.verificar_stock(items)
    raise StockInsuficientePedido(
        [
            {"variante_id": f.variante_id, "pedido": f.pedido, "disponible": max(f.disponible, 0)}
            for f in faltantes
        ]
    )


def _crear_lineas(pedido, items):
    variantes = catalogo.obtener_variantes_por_ids(item.variante_id for item in items)
    imagenes = catalogo.obtener_imagenes_principales({v.producto_id for v in variantes.values()})
    LineaPedido.objects.bulk_create(
        LineaPedido(
            pedido=pedido,
            variante_id=item.variante_id,
            nombre_producto=variantes[item.variante_id].producto_nombre,
            nombre_variante=variantes[item.variante_id].nombre,
            sku=variantes[item.variante_id].sku,
            imagen_url=getattr(imagenes.get(variantes[item.variante_id].producto_id), "url", ""),
            precio_unitario=item.precio_actual,
            cantidad=item.cantidad,
            subtotal=item.precio_actual * item.cantidad,
        )
        for item in items
    )


@transaction.atomic
def crear_pedido(carrito, datos_cliente, metodo_entrega, usuario_id=None):
    items = carrito_services.validar_para_checkout(carrito)
    configuracion = obtener_configuracion()
    pedido = _armar_pedido(datos_cliente, metodo_entrega, usuario_id, items, configuracion)

    # Bloquea el correlativo del año: los pedidos se crean de uno en uno y el límite
    # de pendientes no se puede saltar con peticiones simultáneas.
    pedido.codigo = CorrelativoPedido.siguiente_codigo()
    _comprobar_limite(pedido, configuracion)
    pedido.expira_en = _reservar(
        [(item.variante_id, item.cantidad) for item in items], pedido.codigo, configuracion
    )
    pedido.save()
    _crear_lineas(pedido, items)
    _registrar_cambio(pedido, "", EstadoPedido.PENDIENTE, usuario_id)
    carrito_services.marcar_como_convertido(carrito.pk)
    return pedido


def cotizar_entregas(subtotal):
    costo_domicilio = obtener_configuracion().costo_envio_domicilio
    costos = {
        MetodoEntrega.RECOJO_LOCAL: Decimal("0.00"),
        MetodoEntrega.ENVIO_DOMICILIO: costo_domicilio,
    }
    return {
        metodo: {"costo_envio": costo, "total": subtotal + costo}
        for metodo, costo in costos.items()
    }


def cotizar_carrito(carrito):
    subtotal = carrito_services.obtener_resumen(carrito).subtotal
    return {"subtotal": subtotal, "entregas": cotizar_entregas(subtotal)}


def _formato_soles(monto):
    return f"S/ {monto:,.2f}"


def generar_mensaje_whatsapp(pedido):
    configuracion = obtener_configuracion()
    lineas = [
        f"¡Hola! Acabo de hacer el pedido *{pedido.codigo}* en la web.",
        "",
        "*Productos:*",
    ]
    lineas += [
        f"• {linea.nombre_producto} - Tamaño {linea.nombre_variante} x {linea.cantidad}: "
        f"{_formato_soles(linea.subtotal)}"
        for linea in pedido.lineas.all()
    ]
    if pedido.metodo_entrega == MetodoEntrega.ENVIO_DOMICILIO:
        envio = f"{_formato_soles(pedido.costo_envio)} - envío a domicilio (puede variar según el distrito)"
    else:
        envio = "Gratis - recojo en el local"
    lineas += [
        "",
        f"Subtotal: {_formato_soles(pedido.subtotal)}",
        f"Envío: {envio}",
        f"*Total: {_formato_soles(pedido.total)}*",
        "",
        "*Mis datos:*",
        f"Nombre: {pedido.nombre_completo}",
        f"Teléfono: {pedido.telefono}",
    ]
    if pedido.email:
        lineas.append(f"Correo: {pedido.email}")
    if pedido.notas:
        lineas.append(f"Notas: {pedido.notas}")
    if pedido.metodo_entrega == MetodoEntrega.ENVIO_DOMICILIO:
        lineas += [
            "",
            "*Dirección de envío:*",
            f"{pedido.direccion}, {pedido.distrito}",
            f"Referencia: {pedido.referencia}",
        ]
    lineas += [
        "",
        "¿Me ayudan a coordinar el pago (Yape, Plin o transferencia) y la entrega? ¡Gracias!",
    ]
    adicional = _limpiar(configuracion.mensaje_adicional_whatsapp)
    if adicional:
        lineas += ["", adicional]
    return "\n".join(lineas)


def generar_enlace_whatsapp(pedido):
    numero = obtener_configuracion().numero_whatsapp
    if not numero:
        raise WhatsappNoConfigurado()
    return f"https://wa.me/{numero}?text={quote(generar_mensaje_whatsapp(pedido))}"


def obtener_enlace_whatsapp(pedido):
    try:
        return generar_enlace_whatsapp(pedido)
    except WhatsappNoConfigurado:
        return None


def enlace_chat_cliente(pedido):
    return f"https://wa.me/{CODIGO_PAIS}{pedido.telefono}"


def estados_siguientes(pedido):
    return [
        estado
        for estado in TRANSICIONES.get(pedido.estado, ())
        if METODO_REQUERIDO.get(estado, pedido.metodo_entrega) == pedido.metodo_entrega
    ]


def requiere_motivo(pedido, nuevo_estado):
    return nuevo_estado == EstadoPedido.CANCELADO and pedido.estado != EstadoPedido.PENDIENTE


def _confirmar_reserva(pedido):
    try:
        inventario.confirmar_reserva(pedido.codigo)
        return
    except ReservaInvalida:
        pass
    # La reserva venció: se libera si sigue activa y se intenta reservar de nuevo.
    try:
        inventario.liberar_reserva(pedido.codigo)
    except ReservaInvalida:
        pass
    items = _items_de(pedido)
    try:
        inventario.reservar_stock(items, pedido.codigo, _minutos_reserva(obtener_configuracion()))
    except StockInsuficiente as error:
        raise TransicionInvalida(
            pedido.estado,
            EstadoPedido.CONFIRMADO,
            "La reserva del pedido venció y ya no hay stock suficiente para confirmarlo.",
        ) from error
    inventario.confirmar_reserva(pedido.codigo)


def _liberar_reserva(pedido):
    try:
        inventario.liberar_reserva(pedido.codigo)
    except ReservaInvalida:
        pass


def _validar_transicion(pedido, nuevo_estado, comentario):
    if nuevo_estado not in TRANSICIONES.get(pedido.estado, ()):
        raise TransicionInvalida(pedido.estado, nuevo_estado)
    metodo = METODO_REQUERIDO.get(nuevo_estado)
    if metodo and pedido.metodo_entrega != metodo:
        raise TransicionInvalida(
            pedido.estado,
            nuevo_estado,
            f"Un pedido con {pedido.get_metodo_entrega_display().lower()} no puede pasar a "
            f"'{nuevo_estado}'.",
        )
    if requiere_motivo(pedido, nuevo_estado) and not comentario:
        raise MotivoObligatorio()


@transaction.atomic
def cambiar_estado(pedido, nuevo_estado, usuario_id, comentario=""):
    pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
    comentario = _limpiar(comentario)
    _validar_transicion(pedido, nuevo_estado, comentario)

    anterior = pedido.estado
    campos = ["estado", "fecha_actualizacion"]
    if nuevo_estado == EstadoPedido.CONFIRMADO:
        _confirmar_reserva(pedido)
        pedido.expira_en = None
        campos.append("expira_en")
    elif nuevo_estado == EstadoPedido.CANCELADO:
        if anterior == EstadoPedido.PENDIENTE:
            _liberar_reserva(pedido)
        else:
            inventario.devolver_stock(_items_de(pedido), pedido.codigo)
        pedido.motivo_cancelacion = comentario
        campos.append("motivo_cancelacion")

    pedido.estado = nuevo_estado
    pedido.save(update_fields=campos)
    _registrar_cambio(pedido, anterior, nuevo_estado, usuario_id, comentario)
    return pedido


def _pendientes_vencidos(ahora):
    return Pedido.objects.filter(estado=EstadoPedido.PENDIENTE, expira_en__lte=ahora)


def vencer_pedidos(simular=False, ahora=None):
    ahora = ahora or timezone.now()
    if simular:
        return ResultadoVencimiento(
            tuple(_pendientes_vencidos(ahora).values_list("codigo", flat=True))
        )

    codigos = []
    for pedido_id in list(_pendientes_vencidos(ahora).values_list("pk", flat=True)):
        with transaction.atomic():
            pedido = (
                _pendientes_vencidos(ahora)
                .select_for_update(skip_locked=True)
                .filter(pk=pedido_id)
                .first()
            )
            if pedido is None:
                continue
            _liberar_reserva(pedido)
            pedido.estado = EstadoPedido.VENCIDO
            pedido.save(update_fields=["estado", "fecha_actualizacion"])
            _registrar_cambio(
                pedido, EstadoPedido.PENDIENTE, EstadoPedido.VENCIDO, comentario="Reserva vencida"
            )
            codigos.append(pedido.codigo)
    return ResultadoVencimiento(tuple(codigos))


def _con_detalle(pedidos):
    return pedidos.prefetch_related("lineas")


def obtener_pedido_por_codigo_y_token(codigo, token):
    try:
        token = uuid.UUID(str(token))
    except ValueError:
        return None
    return _con_detalle(Pedido.objects).filter(codigo=codigo, token_acceso=token).first()


def listar_pedidos_de_usuario(usuario_id):
    return _con_detalle(Pedido.objects.filter(usuario_id=usuario_id))


def obtener_pedido_de_usuario(usuario_id, codigo):
    return _con_detalle(Pedido.objects).filter(usuario_id=usuario_id, codigo=codigo).first()
