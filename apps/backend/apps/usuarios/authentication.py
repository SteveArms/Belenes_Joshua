from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    """Lee el access token de la cookie "access" en lugar del header Authorization."""

    def authenticate(self, request):
        token_crudo = request.COOKIES.get(settings.AUTH_COOKIES["ACCESS_NOMBRE"])
        if not token_crudo:
            return None
        token_validado = self.get_validated_token(token_crudo)
        return self.get_user(token_validado), token_validado

    def authenticate_header(self, request):
        # Sin este header DRF respondería 403 en lugar de 401.
        return 'Cookie realm="api"'
