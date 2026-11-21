class CatalogoError(Exception):
    codigo = "error_de_catalogo"
    estado_http = 400


class DatosCatalogoInvalidos(CatalogoError):
    codigo = "datos_invalidos"

    def __init__(self, campos, detalle="Revisa los datos enviados."):
        self.campos = campos
        super().__init__(detalle)


class NoEncontrado(CatalogoError):
    codigo = "no_encontrado"
    estado_http = 404


class SinVarianteActiva(CatalogoError):
    codigo = "sin_variante_activa"
    estado_http = 409

    def __init__(self):
        super().__init__(
            "Un producto activo necesita al menos una variante activa. Si no tiene tamaños, "
            'crea una sola variante "Único".'
        )


class OrdenInvalido(CatalogoError):
    codigo = "orden_invalido"

    def __init__(self):
        super().__init__("Envía todos los ids del producto, cada uno una sola vez.")


class ImagenInvalida(CatalogoError):
    codigo = "imagen_invalida"


class ErrorAlSubirImagen(CatalogoError):
    codigo = "error_al_subir_imagen"
    estado_http = 502

    def __init__(self):
        super().__init__("No se pudo subir la imagen a Cloudinary. Inténtalo de nuevo.")
