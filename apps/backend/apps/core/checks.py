from django.conf import settings
from django.core.checks import Tags, Warning, register

from config.cache import CACHE_MEMORIA


@register(Tags.caches, deploy=True)
def revisar_cache_compartida(app_configs, **kwargs):
    if settings.CACHES["default"]["BACKEND"] != CACHE_MEMORIA:
        return []
    return [
        Warning(
            "La caché está en la memoria de cada proceso.",
            hint=(
                "Define REDIS_URL. Con varios procesos, los límites de intentos (login, "
                "registro, pedidos, carrito) se multiplican y la configuración de la tienda "
                "puede quedar desactualizada en algunos procesos."
            ),
            id="core.W001",
        )
    ]
