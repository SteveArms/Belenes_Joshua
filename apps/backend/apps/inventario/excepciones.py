class InventarioError(Exception):
    # Código y estado HTTP con los que la API responde este error.
    codigo = "error_de_inventario"
    estado_http = 400


class StockInsuficiente(InventarioError):
    codigo = "stock_insuficiente"
    estado_http = 409

    def __init__(self, variante_id, pedido, disponible):
        self.variante_id = variante_id
        self.pedido = pedido
        self.disponible = disponible
        super().__init__(
            f"Stock insuficiente para la variante {variante_id}: "
            f"se pidieron {pedido} y hay {disponible}."
        )


class VarianteNoExiste(InventarioError):
    codigo = "variante_no_existe"
    estado_http = 404

    def __init__(self, variante_id):
        self.variante_id = variante_id
        super().__init__(f"La variante {variante_id} no existe en el catálogo.")


class ReservaInvalida(InventarioError):
    codigo = "reserva_invalida"
    estado_http = 409


class CantidadInvalida(InventarioError, ValueError):
    codigo = "cantidad_invalida"
    estado_http = 400
