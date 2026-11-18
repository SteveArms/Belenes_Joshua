from apps.inventario.excepciones import StockInsuficiente

__all__ = [
    "CantidadInvalida",
    "CarritoError",
    "CarritoNoActivo",
    "CarritoNoValido",
    "CarritoVacio",
    "ItemNoEncontrado",
    "StockInsuficiente",
    "VarianteNoDisponible",
]


class CarritoError(Exception):
    # Código y estado HTTP con los que la API responde este error.
    codigo = "error_de_carrito"
    estado_http = 400


class VarianteNoDisponible(CarritoError):
    codigo = "variante_no_disponible"
    estado_http = 404

    def __init__(self, variante_id):
        self.variante_id = variante_id
        super().__init__(f"La variante {variante_id} no existe o no está a la venta.")


class CantidadInvalida(CarritoError):
    codigo = "cantidad_invalida"
    estado_http = 400

    def __init__(self, cantidad, maximo):
        self.cantidad = cantidad
        self.maximo = maximo
        super().__init__(f"La cantidad debe estar entre 1 y {maximo}; se pidió {cantidad}.")


class ItemNoEncontrado(CarritoError):
    codigo = "item_no_encontrado"
    estado_http = 404

    def __init__(self, item_id):
        self.item_id = item_id
        super().__init__(f"El ítem {item_id} no está en el carrito.")


class CarritoNoActivo(CarritoError):
    codigo = "carrito_no_activo"
    estado_http = 409

    def __init__(self, carrito_id):
        self.carrito_id = carrito_id
        super().__init__(f"El carrito {carrito_id} ya no está activo.")


class CarritoNoValido(CarritoError):
    codigo = "carrito_no_valido"
    estado_http = 409

    def __init__(self, problemas, mensaje=None):
        # Lista de dicts: {"item_id", "variante_id", "avisos", "cantidad_maxima"}.
        self.problemas = problemas
        super().__init__(
            mensaje or "El carrito tiene problemas que impiden continuar con la compra."
        )


class CarritoVacio(CarritoNoValido):
    codigo = "carrito_vacio"

    def __init__(self):
        super().__init__([], "El carrito está vacío.")
