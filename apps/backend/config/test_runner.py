from django.conf import settings
from django.test.runner import DiscoverRunner


class EjecutorTests(DiscoverRunner):
    def __init__(self, *args, **kwargs):
        kwargs["interactive"] = False
        super().__init__(*args, **kwargs)

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
