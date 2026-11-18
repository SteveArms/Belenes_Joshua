from rest_framework.throttling import SimpleRateThrottle

METODOS_SEGUROS = ("GET", "HEAD", "OPTIONS")


class EscrituraCarritoThrottle(SimpleRateThrottle):
    """Limita las escrituras por usuario o, si es invitado, por IP. Las lecturas no cuentan."""

    scope = "carrito_escritura"

    def get_cache_key(self, request, view):
        if request.method in METODOS_SEGUROS:
            return None
        if request.user and request.user.is_authenticated:
            ident = f"usuario-{request.user.pk}"
        else:
            ident = f"ip-{self.get_ident(request)}"
        return self.cache_format % {"scope": self.scope, "ident": ident}
