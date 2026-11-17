class InventarioError(Exception):
    pass


class StockInsuficiente(InventarioError):
    def __init__(self, variante_id, pedido, disponible):
        self.variante_id = variante_id
        self.pedido = pedido
        self.disponible = disponible
        super().__init__(
            f"Stock insuficiente para la variante {variante_id}: "
            f"se pidieron {pedido} y hay {disponible}."
        )


class VarianteNoExiste(InventarioError):
    def __init__(self, variante_id):
        self.variante_id = variante_id
        super().__init__(f"La variante {variante_id} no existe en el catálogo.")


class ReservaInvalida(InventarioError):
    pass


class CantidadInvalida(InventarioError, ValueError):
    pass
