from django.contrib import admin, messages

from apps.auditoria.services import ip_de
from apps.contacto import services
from apps.contacto.models import EstadoMensaje, MensajeContacto


def _accion_cambiar_estado(estado):
    def accion(modeladmin, request, queryset):
        for mensaje in queryset:
            services.cambiar_estado(mensaje, estado, request.user.pk, ip=ip_de(request))
        modeladmin.message_user(
            request,
            f"{queryset.count()} mensaje(s) marcados como «{estado.label}».",
            messages.SUCCESS,
        )

    accion.__name__ = f"marcar_{estado.value}"
    accion.short_description = f"Marcar como «{estado.label}»"
    accion.allowed_permissions = ("change",)
    return accion


@admin.register(MensajeContacto)
class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ("fecha_creacion", "nombre", "email", "asunto", "estado")
    list_filter = ("estado", "asunto")
    search_fields = ("nombre", "email")
    search_help_text = "Busca por nombre o email."
    date_hierarchy = "fecha_creacion"
    list_per_page = 50
    actions = [
        _accion_cambiar_estado(estado)
        for estado in (EstadoMensaje.EN_ATENCION, EstadoMensaje.RESPONDIDO, EstadoMensaje.ARCHIVADO)
    ]
    fieldsets = (
        (
            "Mensaje",
            {"fields": ("fecha_creacion", "nombre", "email", "telefono", "asunto", "mensaje")},
        ),
        ("Atención", {"fields": ("estado", "nota_interna", "atendido_por_id")}),
        ("Origen", {"fields": ("usuario_id", "ip", "fecha_actualizacion")}),
    )
    readonly_fields = (
        "fecha_creacion",
        "nombre",
        "email",
        "telefono",
        "asunto",
        "mensaje",
        "atendido_por_id",
        "usuario_id",
        "ip",
        "fecha_actualizacion",
    )

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):
        if {"estado", "nota_interna"} & set(form.changed_data):
            services.cambiar_estado(
                obj, obj.estado, request.user.pk, obj.nota_interna, ip=ip_de(request)
            )
