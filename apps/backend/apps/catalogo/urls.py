from django.urls import path

from apps.catalogo import views

app_name = "catalogo"

urlpatterns = [
    path("categorias/", views.CategoriasView.as_view(), name="categorias"),
    path("tamanos/", views.TamanosView.as_view(), name="tamanos"),
    path("productos/", views.ProductosView.as_view(), name="productos"),
    path(
        "productos/destacados/",
        views.ProductosDestacadosView.as_view(),
        name="productos_destacados",
    ),
    path("productos/<slug:slug>/", views.ProductoDetalleView.as_view(), name="producto_detalle"),
    path(
        "productos/<slug:slug>/relacionados/",
        views.ProductosRelacionadosView.as_view(),
        name="productos_relacionados",
    ),
]
