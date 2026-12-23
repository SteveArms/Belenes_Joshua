from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html

from apps.auditoria import services as auditoria
from apps.facturacion import services
from apps.facturacion.excepciones import FacturacionError
from apps.facturacion.models import (
    ConfiguracionTienda,
    EstadoPedido,
    HistorialEstadoPedido,
    LineaPedido,
    MetodoEntrega,
    Pedido,
)
from apps.inventario.excepciones import InventarioError
from apps.usuarios import services as usuarios

PENDIENTE = ("#FDF0D5", "#7A4B00")
EN_CURSO = ("#E1ECFB", "#1D4E89")
COLORES_ESTADO = {
    EstadoPedido.PENDIENTE: PENDIENTE,
    EstadoPedido.CONFIRMADO: EN_CURSO,
    EstadoPedido.PAGADO: EN_CURSO,
    EstadoPedido.LISTO_PARA_RECOJO: EN_CURSO,
    EstadoPedido.ENVIADO: EN_CURSO,
    EstadoPedido.ENTREGADO: ("#E3F1E4", "#1E5B2A"),
    EstadoPedido.CANCELADO: ("#FDE2E1", "#8A1C14"),
    EstadoPedido.VENCIDO: ("#ECECEC", "#3D3D3D"),
}

ACCIONES = {
    EstadoPedido.CONFIRMADO: "Confirmar pedido",
    EstadoPedido.PAGADO: "Marcar como pagado",
    EstadoPedido.LISTO_PARA_RECOJO: "Marcar como listo para recojo",
    EstadoPedido.ENVIADO: "Marcar como enviado",
    EstadoPedido.ENTREGADO: "Marcar como entregado",
    EstadoPedido.CANCELADO: "Cancelar pedido",
}

CONSECUENCIAS = {
    EstadoPedido.CONFIRMADO: "El stock reservado se descuenta del inventario.",
    EstadoPedido.CANCELADO: "No se puede deshacer.",
}


def _soles(monto):
    return f"S/ {monto:,.2f}"


def _chip_estado(pedido):
    fondo, texto = COLORES_ESTADO[pedido.estado]
    return format_html(
        '<span style="background:{};color:{};padding:2px 8px;border-radius:4px;'
        'font-weight:600;white-space:nowrap">{}</span>',
        fondo,
        texto,
        pedido.get_estado_display(),
    )


def _consecuencia(pedido, nuevo_estado):
    if nuevo_estado == EstadoPedido.CANCELADO:
        if pedido.estado == EstadoPedido.PENDIENTE:
            return "La reserva de stock se libera. No se puede deshacer."
        return "Las unidades vuelven al stock. No se puede deshacer."
    return CONSECUENCIAS.get(nuevo_estado, "")


class SoloLecturaInline(admin.TabularInline):
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class LineaPedidoInline(SoloLecturaInline):
    model = LineaPedido
    fields = ("nombre_producto", "nombre_variante", "sku", "precio", "cantidad", "importe")
    readonly_fields = fields

    @admin.display(description="precio unitario")
    def precio(self, obj):
        return _soles(obj.precio_unitario)

    @admin.display(description="subtotal")
    def importe(self, obj):
        return _soles(obj.subtotal)


class HistorialFormSet(forms.BaseInlineFormSet):
    # Una sola consulta a usuarios para todo el historial.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        cambios = list(self.get_queryset())
        emails = usuarios.obtener_emails_por_ids({c.usuario_id for c in cambios if c.usuario_id})
        for cambio in cambios:
            cambio.email = emails.get(cambio.usuario_id)


class HistorialEstadoInline(SoloLecturaInline):
    model = HistorialEstadoPedido
    formset = HistorialFormSet
    fields = ("fecha", "estado_anterior", "estado_nuevo", "cambiado_por", "comentario")
    readonly_fields = fields
    verbose_name_plural = "historial de estados"

    @admin.display(description="cambiado por")
    def cambiado_por(self, obj):
        if obj.usuario_id is None:
            return "Cliente o sistema"
        return getattr(obj, "email", None) or f"Usuario {obj.usuario_id}"


class CambioEstadoForm(forms.Form):
    comentario = forms.CharField(
        label="Comentario",
        required=False,
        max_length=255,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, requiere_motivo=False, **kwargs):
        super().__init__(*args, **kwargs)
        campo = self.fields["comentario"]
        if requiere_motivo:
            campo.label = "Motivo de la cancelación"
            campo.required = True
            campo.help_text = "Por ejemplo: el cliente desistió o no se pudo coordinar la entrega."
            campo.error_messages["required"] = "Escribe el motivo de la cancelación."
        else:
            campo.help_text = "Opcional. Queda guardado en el historial del pedido."


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "nombre_completo",
        "telefono",
        "metodo_entrega",
        "total_soles",
        "estado_coloreado",
        "fecha_creacion",
    )
    list_display_links = ("codigo",)
    list_filter = ("estado", "metodo_entrega", "fecha_creacion")
    date_hierarchy = "fecha_creacion"
    search_fields = ("codigo", "nombre_completo", "telefono")
    search_help_text = "Busca por código, nombre o teléfono del cliente."
    list_per_page = 50
    inlines = (LineaPedidoInline, HistorialEstadoInline)
    change_form_template = "admin/facturacion/pedido/change_form.html"
    readonly_fields = (
        "codigo",
        "estado_coloreado",
        "fecha_creacion",
        "expira_en",
        "motivo_cancelacion",
        "nombre_completo",
        "telefono",
        "chat_whatsapp",
        "email",
        "notas",
        "cuenta",
        "metodo_entrega",
        "direccion",
        "distrito",
        "referencia",
        "subtotal_soles",
        "costo_envio_soles",
        "total_soles",
    )
    fieldsets = (
        (
            "Pedido",
            {
                "fields": (
                    "codigo",
                    "estado_coloreado",
                    "fecha_creacion",
                    "expira_en",
                    "motivo_cancelacion",
                )
            },
        ),
        (
            "Cliente",
            {
                "fields": (
                    "nombre_completo",
                    "telefono",
                    "chat_whatsapp",
                    "email",
                    "notas",
                    "cuenta",
                )
            },
        ),
        ("Entrega", {"fields": ("metodo_entrega", "direccion", "distrito", "referencia")}),
        ("Montos", {"fields": ("subtotal_soles", "costo_envio_soles", "total_soles")}),
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def puede_cambiar_estado(self, request):
        return request.user.has_perm("facturacion.change_pedido")

    def get_fieldsets(self, request, obj=None):
        if obj is not None and obj.metodo_entrega == MetodoEntrega.RECOJO_LOCAL:
            return tuple(
                (titulo, {"fields": ("metodo_entrega",)}) if titulo == "Entrega" else (titulo, op)
                for titulo, op in self.fieldsets
            )
        return self.fieldsets

    @admin.display(description="estado", ordering="estado")
    def estado_coloreado(self, obj):
        return _chip_estado(obj)

    @admin.display(description="total", ordering="total")
    def total_soles(self, obj):
        return _soles(obj.total)

    @admin.display(description="subtotal")
    def subtotal_soles(self, obj):
        return _soles(obj.subtotal)

    @admin.display(description="costo de envío")
    def costo_envio_soles(self, obj):
        return _soles(obj.costo_envio) if obj.costo_envio else "Gratis"

    @admin.display(description="WhatsApp")
    def chat_whatsapp(self, obj):
        return format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer">'
            "Abrir chat de WhatsApp con {}</a> (se abre en otra pestaña)",
            services.enlace_chat_cliente(obj),
            obj.nombre_completo,
        )

    @admin.display(description="cuenta")
    def cuenta(self, obj):
        if obj.usuario_id is None:
            return "Invitado"
        email = usuarios.obtener_emails_por_ids([obj.usuario_id]).get(obj.usuario_id)
        return email or f"Usuario {obj.usuario_id} no encontrado"

    def change_view(self, request, object_id, form_url="", extra_context=None):
        pedido = self.get_object(request, object_id)
        extra_context = extra_context or {}
        if pedido is not None and self.puede_cambiar_estado(request):
            extra_context["acciones_estado"] = [
                {
                    "etiqueta": ACCIONES[estado],
                    "url": reverse("admin:facturacion_pedido_estado", args=[pedido.pk, estado]),
                    "destructiva": estado == EstadoPedido.CANCELADO,
                }
                for estado in services.estados_siguientes(pedido)
            ]
        return super().change_view(request, object_id, form_url, extra_context)

    def get_urls(self):
        propias = [
            path(
                "<int:pk>/estado/<str:estado>/",
                self.admin_site.admin_view(self.vista_cambiar_estado),
                name="facturacion_pedido_estado",
            )
        ]
        return propias + super().get_urls()

    def vista_cambiar_estado(self, request, pk, estado):
        pedido = get_object_or_404(Pedido, pk=pk)
        if not self.puede_cambiar_estado(request):
            raise PermissionDenied
        detalle = reverse("admin:facturacion_pedido_change", args=[pedido.pk])
        if estado not in services.estados_siguientes(pedido):
            self.message_user(
                request,
                f"El pedido {pedido.codigo} está {pedido.get_estado_display().lower()} "
                "y ya no admite ese cambio.",
                messages.WARNING,
            )
            return redirect(detalle)

        requiere_motivo = services.requiere_motivo(pedido, estado)
        datos = request.POST if request.method == "POST" else None
        form = CambioEstadoForm(datos, requiere_motivo=requiere_motivo)
        if request.method == "POST" and form.is_valid():
            try:
                pedido = services.cambiar_estado(
                    pedido,
                    estado,
                    request.user.pk,
                    form.cleaned_data["comentario"],
                    ip=auditoria.ip_de(request),
                )
            except (FacturacionError, InventarioError) as error:
                form.add_error(None, str(error))
            else:
                self.message_user(
                    request,
                    f"Pedido {pedido.codigo}: {pedido.get_estado_display().lower()}.",
                    messages.SUCCESS,
                )
                return redirect(detalle)

        accion = ACCIONES[estado]
        contexto = {
            **self.admin_site.each_context(request),
            "title": f"{accion} {pedido.codigo}",
            "opts": self.model._meta,
            "pedido": pedido,
            "estado_actual": _chip_estado(pedido),
            "total": _soles(pedido.total),
            "accion": accion,
            "consecuencia": _consecuencia(pedido, estado),
            "destructiva": estado == EstadoPedido.CANCELADO,
            "url_detalle": detalle,
            "form": form,
        }
        return TemplateResponse(request, "admin/facturacion/pedido/cambiar_estado.html", contexto)


@admin.register(ConfiguracionTienda)
class ConfiguracionTiendaAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Contacto",
            {
                "fields": (
                    "numero_whatsapp",
                    "mensaje_adicional_whatsapp",
                    "telefono_contacto",
                    "email_contacto",
                )
            },
        ),
        ("Redes sociales", {"fields": ("url_facebook", "url_instagram", "url_tiktok")}),
        (
            "Local",
            {
                "fields": (
                    "direccion_local",
                    "referencia_local",
                    "horario_atencion",
                    "url_mapa_embed",
                    "url_google_maps",
                )
            },
        ),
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
        ("Panel", {"fields": ("meta_ventas_mensual",)}),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        configuracion = services.obtener_configuracion()
        if self.has_view_or_change_permission(request, configuracion):
            return redirect("admin:facturacion_configuraciontienda_change", configuracion.pk)
        return super().changelist_view(request, extra_context)
