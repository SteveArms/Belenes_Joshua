from django.contrib import admin
from django.contrib.admin.views.main import ChangeList
from django.db.models import Count, Sum
from django.forms.models import BaseInlineFormSet

from apps.carrito.models import Carrito, ItemCarrito
from apps.catalogo import services as catalogo
from apps.usuarios import services as usuarios

INVITADO = "Invitado"


class SoloLectura:
    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class TipoCarritoFilter(admin.SimpleListFilter):
    title = "tipo"
    parameter_name = "tipo"

    def lookups(self, request, model_admin):
        return (("usuario", "Usuario"), ("invitado", "Invitado"))

    def queryset(self, request, queryset):
        if self.value() == "usuario":
            return queryset.filter(usuario_id__isnull=False)
        if self.value() == "invitado":
            return queryset.filter(usuario_id__isnull=True)
        return queryset


class ItemsFormSet(BaseInlineFormSet):
    # Una sola consulta al catálogo para todos los ítems del carrito.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        items = list(self.get_queryset())
        variantes = catalogo.obtener_variantes_por_ids(item.variante_id for item in items)
        for item in items:
            item.variante = variantes.get(item.variante_id)


class ItemCarritoInline(SoloLectura, admin.TabularInline):
    model = ItemCarrito
    formset = ItemsFormSet
    extra = 0
    can_delete = False
    fields = ("producto", "tamano", "sku", "cantidad", "precio_al_agregar", "fecha_agregado")
    readonly_fields = fields

    def _variante(self, obj):
        if not hasattr(obj, "variante"):
            obj.variante = catalogo.obtener_variantes_por_ids([obj.variante_id]).get(
                obj.variante_id
            )
        return obj.variante

    @admin.display(description="producto")
    def producto(self, obj):
        variante = self._variante(obj)
        return variante.producto_nombre if variante else f"Variante {obj.variante_id} no encontrada"

    @admin.display(description="tamaño")
    def tamano(self, obj):
        variante = self._variante(obj)
        return variante.nombre if variante else "—"

    @admin.display(description="SKU")
    def sku(self, obj):
        variante = self._variante(obj)
        return variante.sku if variante else "—"


class CarritoChangeList(ChangeList):
    # Una sola consulta a usuarios por página en lugar de una por fila.
    def get_results(self, request):
        super().get_results(request)
        emails = usuarios.obtener_emails_por_ids(
            {c.usuario_id for c in self.result_list if c.usuario_id}
        )
        for carrito in self.result_list:
            carrito.email = emails.get(carrito.usuario_id)


@admin.register(Carrito)
class CarritoAdmin(SoloLectura, admin.ModelAdmin):
    list_display = (
        "id",
        "dueno",
        "cantidad_items",
        "unidades",
        "estado",
        "fecha_creacion",
        "fecha_actualizacion",
    )
    list_filter = ("estado", TipoCarritoFilter)
    date_hierarchy = "fecha_actualizacion"
    fields = (
        "dueno",
        "usuario_id",
        "token_invitado",
        "estado",
        "fecha_creacion",
        "fecha_actualizacion",
    )
    readonly_fields = fields
    inlines = [ItemCarritoInline]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(total_items=Count("items"), total_unidades=Sum("items__cantidad"))
        )

    def get_changelist(self, request, **kwargs):
        return CarritoChangeList

    @admin.display(description="dueño")
    def dueno(self, obj):
        if obj.usuario_id is None:
            return INVITADO
        if not hasattr(obj, "email"):
            obj.email = usuarios.obtener_emails_por_ids([obj.usuario_id]).get(obj.usuario_id)
        return obj.email or f"Usuario {obj.usuario_id} no encontrado"

    @admin.display(description="ítems", ordering="total_items")
    def cantidad_items(self, obj):
        return obj.total_items

    @admin.display(description="unidades", ordering="total_unidades")
    def unidades(self, obj):
        return obj.total_unidades or 0
