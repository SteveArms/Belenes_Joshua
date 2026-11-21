from rest_framework.response import Response

from apps.panel import services
from apps.panel.serializers import MetricasSerializer
from apps.panel.views.comun import VistaPanel
from apps.usuarios.permisos import EsPersonal


class MetricasView(VistaPanel):
    permission_classes = (EsPersonal,)
    http_method_names = ("get", "head", "options")

    def get(self, request):
        return Response(MetricasSerializer(services.obtener_metricas(request.user)).data)
