from django.contrib import admin, messages
from django.contrib.admin.views.main import ChangeList
from django.core.exceptions import PermissionDenied
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html

from apps.catalogo import services as catalogo
from apps.inventario import services
from apps.inventario.excepciones import InventarioError
from apps.inventario.forms import ENTRADA, MovimientoStockForm, StockForm
from apps.inventario.models import EstadoStock, MovimientoInventario, ReservaStock, Stock

COLORES_ESTADO = {
    EstadoStock.AGOTADO: ("#FDE2E1", "#8A1C14"),
    EstadoStock.STOCK_BAJO: ("#FDF0D5", "#7A4B00"),
    EstadoStock.OK: ("#E3F1E4", "#1E5B2A"),
}


class EstadoStockFilter(admin.SimpleListFilter):
    title = "estado"
    parameter_name = "estado"

    def lookups(self, request, model_admin):
        return EstadoStock.choices

    def queryset(self, request, queryset):
        if self.value() is None:
            return queryset
        queryset = queryset.annotate(vendible=F("cantidad_disponible") - F("cantidad_reservada"))
        if self.value() == EstadoStock.AGOTADO:
            return queryset.filter(vendible__lte=0)
        if self.value() == EstadoStock.STOCK_BAJO:
            return queryset.filter(vendible__gt=0, vendible__lte=F("umbral_stock_bajo"))
        if self.value() == EstadoStock.OK:
            return queryset.filter(vendible__gt=F("umbral_stock_bajo"))
        return queryset


class StockChangeList(ChangeList):
    # Una sola consulta al catálogo por página en lugar de una por fila.
    def get_results(self, request):
        super().get_results(request)
        variantes = catalogo.obtener_variantes_por_ids(s.variante_id for s in self.result_list)
        for stock in self.result_list:
            stock.variante = variantes.get(stock.variante_id)


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    form = StockForm
    list_display = (
        "producto",
        "tamano",
        "sku",
        "cantidad_disponible",
        "cantidad_reservada",
        "vendible",
        "estado",
    )
    list_filter = (EstadoStockFilter,)
    search_fields = ("variante_id",)
    search_help_text = "Busca por SKU, nombre del producto, tamaño o id de variante."
    actions = ["registrar_movimiento"]

    def get_changelist(self, request, **kwargs):
        return StockChangeList

    def get_readonly_fields(self, request, obj=None):
        campos = ("producto", "tamano", "sku", "cantidad_disponible", "cantidad_reservada")
        campos += ("vendible", "estado", "fecha_actualizacion")
        return campos if obj is None else ("variante_id", *campos)

    def get_fields(self, request, obj=None):
        if obj is None:
            return ("variante_id", "umbral_stock_bajo")
        return (
            "variante_id",
            "producto",
            "tamano",
            "sku",
            "cantidad_disponible",
            "cantidad_reservada",
            "vendible",
            "estado",
            "umbral_stock_bajo",
            "fecha_actualizacion",
        )

    def get_search_results(self, request, queryset, search_term):
        termino = search_term.strip()
        if not termino:
            return queryset, False
        ids = set(catalogo.buscar_ids_variantes(termino))
        if termino.isdigit():
            ids.add(int(termino))
        return queryset.filter(variante_id__in=ids), False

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

    @admin.display(description="vendible")
    def vendible(self, obj):
        return obj.cantidad_vendible

    @admin.display(description="estado")
    def estado(self, obj):
        fondo, texto = COLORES_ESTADO[obj.estado]
        return format_html(
            '<span style="background:{};color:{};padding:2px 8px;border-radius:4px;'
            'font-weight:600;white-space:nowrap">{}</span>',
            fondo,
            texto,
            EstadoStock(obj.estado).label,
        )

    @admin.action(description="Registrar entrada o ajuste")
    def registrar_movimiento(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request, "Selecciona un solo stock para registrar el movimiento.", messages.WARNING
            )
            return None
        return redirect("admin:inventario_stock_movimiento", queryset.get().pk)

    def get_urls(self):
        propias = [
            path(
                "<int:pk>/movimiento/",
                self.admin_site.admin_view(self.vista_movimiento),
                name="inventario_stock_movimiento",
            )
        ]
        return propias + super().get_urls()

    def vista_movimiento(self, request, pk):
        stock = get_object_or_404(Stock, pk=pk)
        if not self.has_change_permission(request, stock):
            raise PermissionDenied
        form = MovimientoStockForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            datos = form.cleaned_data
            registrar = (
                services.registrar_entrada if datos["tipo"] == ENTRADA else services.ajustar_stock
            )
            try:
                resultado = registrar(
                    stock.variante_id, datos["cantidad"], datos["motivo"], request.user.pk
                )
            except InventarioError as error:
                form.add_error(None, str(error))
            else:
                self.message_user(
                    request,
                    f"Movimiento registrado. Disponible: {resultado.disponible}, "
                    f"vendible: {resultado.vendible}.",
                    messages.SUCCESS,
                )
                return redirect(reverse("admin:inventario_stock_changelist"))
        contexto = {
            **self.admin_site.each_context(request),
            "title": "Registrar entrada o ajuste",
            "opts": self.model._meta,
            "stock": stock,
            "producto": self.producto(stock),
            "tamano": self.tamano(stock),
            "form": form,
        }
        return TemplateResponse(request, "admin/inventario/stock/movimiento.html", contexto)


class SoloLecturaAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(SoloLecturaAdmin):
    list_display = (
        "fecha",
        "variante_id",
        "tipo",
        "cantidad",
        "stock_resultante",
        "motivo",
        "referencia",
        "usuario_id",
    )
    list_filter = ("tipo", "fecha")
    date_hierarchy = "fecha"
    search_fields = ("referencia", "motivo")


@admin.register(ReservaStock)
class ReservaStockAdmin(SoloLecturaAdmin):
    list_display = (
        "referencia",
        "variante_id",
        "cantidad",
        "estado",
        "expira_en",
        "fecha_creacion",
    )
    list_filter = ("estado", "expira_en", "fecha_creacion")
    date_hierarchy = "fecha_creacion"
    search_fields = ("referencia",)
