from django.urls import path

from apps.catalogo import views

app_name = "catalogo"

urlpatterns = [
    path(
        "categorias/destacadas/",
        views.CategoriasDestacadasView.as_view(),
        name="categorias_destacadas",
    ),
    path(
        "productos/destacados/",
        views.ProductosDestacadosView.as_view(),
        name="productos_destacados",
    ),
]
