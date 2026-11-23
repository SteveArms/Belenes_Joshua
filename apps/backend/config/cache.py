"""Caché de Django: Redis si hay REDIS_URL; si no, memoria del proceso (solo desarrollo)."""

CACHE_MEMORIA = "django.core.cache.backends.locmem.LocMemCache"
CACHE_REDIS = "django.core.cache.backends.redis.RedisCache"
SEGUNDOS_ESPERA_REDIS = 2


def configurar_caches(redis_url):
    if not redis_url:
        return {"default": {"BACKEND": CACHE_MEMORIA}}
    return {
        "default": {
            "BACKEND": CACHE_REDIS,
            "LOCATION": redis_url,
            "KEY_PREFIX": "belenes",
            "OPTIONS": {
                "socket_connect_timeout": SEGUNDOS_ESPERA_REDIS,
                "socket_timeout": SEGUNDOS_ESPERA_REDIS,
            },
        }
    }
