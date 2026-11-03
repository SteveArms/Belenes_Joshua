from django.middleware.csrf import CsrfViewMiddleware

from apps.usuarios.exceptions import CSRFInvalido

METODOS_SEGUROS = ("GET", "HEAD", "OPTIONS", "TRACE")


class _VerificadorCSRF(CsrfViewMiddleware):
    def _reject(self, request, reason):
        return reason


def validar_csrf(request):
    """
    Exige el header X-CSRFToken (igual a la cookie csrftoken) y un Origin de confianza
    en los métodos que modifican datos. Mismo mecanismo que SessionAuthentication de DRF.
    """
    if request.method in METODOS_SEGUROS:
        return
    verificador = _VerificadorCSRF(lambda _request: None)
    verificador.process_request(request)
    motivo = verificador.process_view(request, None, (), {})
    if motivo:
        raise CSRFInvalido()
