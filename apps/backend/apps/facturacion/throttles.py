from rest_framework.throttling import SimpleRateThrottle


class _CrearPedidoThrottle(SimpleRateThrottle):
    def get_cache_key(self, request, view):
        if request.method != "POST":
            return None
        if request.user and request.user.is_authenticated:
            ident = f"usuario-{request.user.pk}"
        else:
            ident = f"ip-{self.get_ident(request)}"
        return self.cache_format % {"scope": self.scope, "ident": ident}


class CrearPedidoMinutoThrottle(_CrearPedidoThrottle):
    scope = "pedidos_por_minuto"


class CrearPedidoHoraThrottle(_CrearPedidoThrottle):
    scope = "pedidos_por_hora"
