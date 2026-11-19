from django.core.cache import cache

from apps.facturacion.models import CLAVE_CACHE_CONFIGURACION, ConfiguracionTienda

SEGUNDOS_CACHE_CONFIGURACION = 60 * 60


def obtener_configuracion():
    configuracion = cache.get(CLAVE_CACHE_CONFIGURACION)
    if configuracion is None:
        configuracion, _ = ConfiguracionTienda.objects.get_or_create(pk=1)
        cache.set(CLAVE_CACHE_CONFIGURACION, configuracion, SEGUNDOS_CACHE_CONFIGURACION)
    return configuracion
