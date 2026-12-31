"""Enrutado raíz: cada módulo de negocio se monta bajo /api/<modulo>/."""

from django.contrib import admin
from django.urls import include, path

from config.views import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    path("api/usuarios/", include("apps.usuarios.urls")),
    path("api/catalogo/", include("apps.catalogo.urls")),
    path("api/inventario/", include("apps.inventario.urls")),
    path("api/carrito/", include("apps.carrito.urls")),
    path("api/facturacion/", include("apps.facturacion.urls")),
    path("api/contacto/", include("apps.contacto.urls")),
    path("api/contenido/", include("apps.contenido.urls")),
    path("api/panel/", include("apps.panel.urls")),
]
