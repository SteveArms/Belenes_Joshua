from django.urls import path

from apps.contenido import views

app_name = "contenido"

urlpatterns = [
    path("nosotros/", views.NosotrosView.as_view(), name="nosotros"),
]
