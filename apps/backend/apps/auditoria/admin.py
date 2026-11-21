from django.contrib import admin

from apps.auditoria.models import RegistroAuditoria


@admin.register(RegistroAuditoria)
class RegistroAuditoriaAdmin(admin.ModelAdmin):
    list_display = ("fecha", "usuario_id", "modulo", "accion", "objeto_tipo", "objeto_id", "ip")
    list_filter = ("modulo", "accion", "fecha")
    search_fields = ("descripcion", "objeto_id", "=usuario_id", "ip")
    search_help_text = "Busca por descripción, id del objeto, id del usuario o IP."
    date_hierarchy = "fecha"
    list_per_page = 50
    fields = (
        "fecha",
        "usuario_id",
        "modulo",
        "accion",
        "objeto_tipo",
        "objeto_id",
        "descripcion",
        "datos_antes",
        "datos_despues",
        "ip",
    )
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
