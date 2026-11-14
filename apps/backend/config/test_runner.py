import cloudinary
from django.conf import settings
from django.test.runner import DiscoverRunner
from django.test.utils import override_settings

ALMACENAMIENTO_TESTS = {
    **settings.STORAGES,
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
}


class EjecutorTests(DiscoverRunner):
    def __init__(self, *args, **kwargs):
        kwargs["interactive"] = False
        super().__init__(*args, **kwargs)

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
        self._almacenamiento = override_settings(STORAGES=ALMACENAMIENTO_TESTS)
        self._almacenamiento.enable()
        cloudinary.config(cloud_name="nube-de-pruebas", api_key="clave", api_secret="secreto")

    def teardown_test_environment(self, **kwargs):
        self._almacenamiento.disable()
        super().teardown_test_environment(**kwargs)
