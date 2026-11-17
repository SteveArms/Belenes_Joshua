from django.urls import path

from apps.inventario import views

app_name = "inventario"

urlpatterns = [
    path(
        "disponibilidad/variantes/",
        views.DisponibilidadVariantesView.as_view(),
        name="disponibilidad_variantes",
    ),
    path(
        "disponibilidad/productos/",
        views.DisponibilidadProductosView.as_view(),
        name="disponibilidad_productos",
    ),
    path("stock/", views.StockView.as_view(), name="stock"),
    path("movimientos/", views.MovimientosView.as_view(), name="movimientos"),
    path("entradas/", views.EntradasView.as_view(), name="entradas"),
    path("ajustes/", views.AjustesView.as_view(), name="ajustes"),
]
