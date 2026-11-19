from django.contrib import admin
from django.shortcuts import redirect

from apps.facturacion.models import ConfiguracionTienda
from apps.facturacion.services import obtener_configuracion


@admin.register(ConfiguracionTienda)
class ConfiguracionTiendaAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Contacto", {"fields": ("numero_whatsapp", "mensaje_adicional_whatsapp")}),
        ("Local", {"fields": ("direccion_local", "referencia_local", "horario_atencion")}),
        (
            "Pedidos",
            {
                "fields": (
                    "costo_envio_domicilio",
                    "horas_reserva",
                    "max_pedidos_pendientes_por_telefono",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        configuracion = obtener_configuracion()
        if self.has_view_or_change_permission(request, configuracion):
            return redirect("admin:facturacion_configuraciontienda_change", configuracion.pk)
        return super().changelist_view(request, extra_context)
