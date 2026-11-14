from django.conf import settings
from django.test.runner import DiscoverRunner


class EjecutorTests(DiscoverRunner):
    """
    Runner de `manage.py test` para el proyecto:
    - Nunca pide confirmación: si quedó una BD de tests de una ejecución anterior, la recrea
      (antes se quedaba esperando un "yes" que no llegaba). Con --keepdb se reutiliza.
    - Usa un hasher rápido: PBKDF2 ralentiza cada test que crea usuarios o hace login.
    """

    def __init__(self, *args, **kwargs):
        kwargs["interactive"] = False
        super().__init__(*args, **kwargs)

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
