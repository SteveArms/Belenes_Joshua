class FacturacionError(Exception):
    codigo = "error_de_facturacion"
    estado_http = 400


class DatosPedidoInvalidos(FacturacionError):
    codigo = "datos_invalidos"
    estado_http = 400

    def __init__(self, campos):
        self.campos = campos
        super().__init__("Revisa los datos del pedido.")


class LimitePedidosPendientes(FacturacionError):
    codigo = "limite_pedidos_pendientes"
    estado_http = 409

    def __init__(self, maximo):
        self.maximo = maximo
        pendientes = "un pedido pendiente" if maximo == 1 else f"{maximo} pedidos pendientes"
        super().__init__(
            f"Ya tienes {pendientes} de coordinar. Escríbenos por WhatsApp para "
            "completarlos antes de hacer uno nuevo."
        )


class StockInsuficientePedido(FacturacionError):
    codigo = "stock_insuficiente"
    estado_http = 409

    def __init__(self, faltantes):
        self.faltantes = faltantes
        super().__init__("No hay stock suficiente para algunos productos del pedido.")


class TransicionInvalida(FacturacionError):
    codigo = "transicion_invalida"
    estado_http = 409

    def __init__(self, estado_actual, estado_nuevo, motivo=None):
        self.estado_actual = estado_actual
        self.estado_nuevo = estado_nuevo
        super().__init__(
            motivo or f"Un pedido en estado '{estado_actual}' no puede pasar a '{estado_nuevo}'."
        )


class MotivoObligatorio(FacturacionError):
    codigo = "motivo_obligatorio"
    estado_http = 400

    def __init__(self):
        super().__init__("Indica el motivo de la cancelación.")


class WhatsappNoConfigurado(FacturacionError):
    codigo = "whatsapp_no_configurado"
    estado_http = 503

    def __init__(self):
        super().__init__("La tienda aún no configuró su número de WhatsApp.")
