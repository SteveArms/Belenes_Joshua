from django.urls import path

from apps.contacto import views

app_name = "contacto"

urlpatterns = [
    path("mensajes/", views.MensajesView.as_view(), name="mensajes"),
]
