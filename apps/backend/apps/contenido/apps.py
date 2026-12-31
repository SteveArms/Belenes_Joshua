from django.apps import AppConfig


class ContenidoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.contenido"
    label = "contenido"
    verbose_name = "Contenido de la web"
