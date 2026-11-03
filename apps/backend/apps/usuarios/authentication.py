from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.usuarios.csrf import validar_csrf


class CookieJWTAuthentication(JWTAuthentication):
    """Lee el access token de la cookie "access" en lugar del header Authorization."""

    def authenticate(self, request):
        token_crudo = request.COOKIES.get(settings.AUTH_COOKIES["ACCESS_NOMBRE"])
        if not token_crudo:
            return None
        token_validado = self.get_validated_token(token_crudo)
        usuario = self.get_user(token_validado)
        # El navegador envía la cookie solo, así que hay que exigir CSRF.
        validar_csrf(request)
        return usuario, token_validado

    def authenticate_header(self, request):
        # Sin este header DRF respondería 403 en lugar de 401.
        return 'Cookie realm="api"'
