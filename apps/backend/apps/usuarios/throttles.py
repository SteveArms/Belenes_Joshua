from rest_framework.throttling import SimpleRateThrottle

from apps.usuarios.models import Usuario, normalizar_email


def _email_de(request):
    email = request.data.get("email") if hasattr(request.data, "get") else None
    if not isinstance(email, str) or not email.strip():
        return None
    return normalizar_email(email)


class _PorIPThrottle(SimpleRateThrottle):
    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class LoginIPThrottle(_PorIPThrottle):
    scope = "login_ip"


class RegistroIPThrottle(_PorIPThrottle):
    scope = "registro_ip"


class LoginEmailThrottle(SimpleRateThrottle):
    """Frena el ataque a una misma cuenta aunque llegue desde muchas IPs."""

    scope = "login_email"

    def get_cache_key(self, request, view):
        email = _email_de(request)
        if email is None:
            return None
        return self.cache_format % {"scope": self.scope, "ident": email}


class _LoginPersonalThrottle(LoginEmailThrottle):
    """Límite más estricto para las cuentas del personal; a los clientes no les afecta."""

    def get_cache_key(self, request, view):
        email = _email_de(request)
        if email is None or not Usuario.objects.filter(email__iexact=email, is_staff=True).exists():
            return None
        return self.cache_format % {"scope": self.scope, "ident": email}


class LoginPersonalMinutoThrottle(_LoginPersonalThrottle):
    scope = "login_personal_minuto"


class LoginPersonalHoraThrottle(_LoginPersonalThrottle):
    scope = "login_personal_hora"


class CambiarPasswordThrottle(SimpleRateThrottle):
    """Frena a quien tenga una sesión robada e intente adivinar la contraseña actual."""

    scope = "cambiar_password"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}
