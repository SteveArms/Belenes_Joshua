import cloudinary
from django.conf import settings
from django.test.runner import DiscoverRunner
from django.test.utils import override_settings

ALMACENAMIENTO_TESTS = {
    **settings.STORAGES,
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
}
CACHES_TESTS = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


class EjecutorTests(DiscoverRunner):
    def __init__(self, *args, **kwargs):
        kwargs["interactive"] = False
        super().__init__(*args, **kwargs)

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
        self._ajustes_tests = override_settings(STORAGES=ALMACENAMIENTO_TESTS, CACHES=CACHES_TESTS)
        self._ajustes_tests.enable()
        cloudinary.config(cloud_name="nube-de-pruebas", api_key="clave", api_secret="secreto")

    def teardown_test_environment(self, **kwargs):
        self._ajustes_tests.disable()
        super().teardown_test_environment(**kwargs)
