from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalogo.excepciones import CatalogoError
from apps.contacto.excepciones import ContactoError
from apps.facturacion.excepciones import FacturacionError
from apps.inventario.excepciones import InventarioError


class Paginacion(PageNumberPagination):
    page_query_param = "pagina"
    page_size_query_param = "por_pagina"
    max_page_size = 100

    def get_paginated_response(self, data, **extra):
        return Response(
            {
                "count": self.page.paginator.count,
                "total_paginas": self.page.paginator.num_pages,
                "pagina": self.page.number,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                **extra,
                "results": data,
            }
        )


def validar(serializer_class, datos, parcial=False):
    serializer = serializer_class(data=datos, partial=parcial)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def paginar(vista, queryset, convertir, serializer_class, **extra):
    paginacion = Paginacion()
    pagina = paginacion.paginate_queryset(queryset, vista.request, view=vista)
    datos = serializer_class(convertir(pagina), many=True).data
    return paginacion.get_paginated_response(datos, **extra)


class VistaPanel(APIView):
    """Convierte los errores de negocio en {"error", "detalle"} con su código HTTP."""

    def handle_exception(self, exc):
        if isinstance(exc, (FacturacionError, InventarioError, CatalogoError, ContactoError)):
            cuerpo = {"error": exc.codigo, "detalle": str(exc)}
            if getattr(exc, "campos", None):
                cuerpo["campos"] = exc.campos
            return Response(cuerpo, status=exc.estado_http)
        return super().handle_exception(exc)
