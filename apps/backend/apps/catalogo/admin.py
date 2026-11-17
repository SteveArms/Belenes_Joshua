from django import forms
from django.conf import settings
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db.models import Count, Max, Min, Q
from django.forms.models import BaseInlineFormSet
from django.utils.html import format_html

from apps.catalogo.models import Categoria, ImagenProducto, Producto, VarianteProducto


def _miniatura(imagen, lado=80):
    if not imagen:
        return "—"
    url = imagen.build_url(
        width=lado * 2, height=lado * 2, crop="fill", fetch_format="auto", quality="auto"
    )
    return format_html(
        '<img src="{}" alt="" width="{}" height="{}" style="object-fit: cover; border-radius: 4px">',
        url,
        lado,
        lado,
    )


class ImagenProductoFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        principales = sum(
            1
            for form in self.forms
            if form.cleaned_data
            and not form.cleaned_data.get("DELETE")
            and form.cleaned_data.get("es_principal")
        )
        if principales > 1:
            raise ValidationError("Solo puede haber una imagen principal.")


class VarianteProductoFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if not self.instance.activo:
            return
        activas = sum(
            1
            for form in self.forms
            if form.cleaned_data
            and not form.cleaned_data.get("DELETE")
            and form.cleaned_data.get("activa")
        )
        if activas == 0:
            raise ValidationError(
                "Un producto activo necesita al menos una variante activa. Si no tiene tamaños, "
                'crea una sola variante "Único".'
            )


CAMPOS_VARIANTE = (
    "nombre",
    "sku",
    "precio",
    "precio_anterior",
    "alto_cm",
    "ancho_cm",
    "orden",
    "activa",
)


class VarianteProductoForm(forms.ModelForm):
    class Meta:
        model = VarianteProducto
        fields = CAMPOS_VARIANTE

    def clean_sku(self):
        return self.cleaned_data["sku"].strip().upper() or None


class VarianteProductoInline(admin.TabularInline):
    model = VarianteProducto
    form = VarianteProductoForm
    formset = VarianteProductoFormSet
    extra = 1
    fields = CAMPOS_VARIANTE


class ImagenProductoInline(admin.TabularInline):
    model = ImagenProducto
    formset = ImagenProductoFormSet
    extra = 1
    fields = ("miniatura", "imagen", "texto_alternativo", "orden", "es_principal")
    readonly_fields = ("miniatura",)

    @admin.display(description="vista previa")
    def miniatura(self, obj):
        return _miniatura(obj.imagen)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("miniatura", "nombre", "padre", "orden", "es_destacada", "activa")
    list_display_links = ("miniatura", "nombre")
    list_editable = ("orden", "es_destacada", "activa")
    list_filter = (("padre", admin.RelatedOnlyFieldListFilter), "es_destacada", "activa")
    list_select_related = ("padre",)
    search_fields = ("nombre",)
    prepopulated_fields = {"slug": ("nombre",)}
    readonly_fields = ("miniatura",)
    fields = (
        "nombre",
        "slug",
        "padre",
        "descripcion",
        "miniatura",
        "imagen",
        "orden",
        "es_destacada",
        "activa",
    )

    @admin.display(description="imagen")
    def miniatura(self, obj):
        return _miniatura(obj.imagen, lado=48)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    inlines = [VarianteProductoInline, ImagenProductoInline]
    list_display = (
        "nombre",
        "categoria",
        "rango_precios",
        "cantidad_variantes",
        "es_destacado",
        "activo",
        "disponible_desde",
        "disponible_hasta",
    )
    list_editable = ("es_destacado", "activo")
    list_filter = ("activo", "es_destacado", "categoria")
    list_select_related = ("categoria__padre",)
    search_fields = ("nombre", "variantes__sku")
    autocomplete_fields = ("categoria",)
    prepopulated_fields = {"slug": ("nombre",)}
    readonly_fields = ("fecha_creacion", "fecha_actualizacion")
    fieldsets = (
        (None, {"fields": ("nombre", "slug", "categoria", "descripcion_corta", "descripcion")}),
        ("Visibilidad", {"fields": ("activo", "es_destacado")}),
        ("Temporada", {"fields": ("disponible_desde", "disponible_hasta")}),
        ("Fechas", {"fields": ("fecha_creacion", "fecha_actualizacion")}),
    )

    def get_queryset(self, request):
        activas = Q(variantes__activa=True)
        return (
            super()
            .get_queryset(request)
            .annotate(
                precio_minimo=Min("variantes__precio", filter=activas),
                precio_maximo=Max("variantes__precio", filter=activas),
                total_variantes=Count("variantes"),
            )
        )

    @admin.display(description="precios", ordering="precio_minimo")
    def rango_precios(self, obj):
        if obj.precio_minimo is None:
            return "Sin variantes activas"
        if obj.precio_minimo == obj.precio_maximo:
            return f"{settings.MONEDA} {obj.precio_minimo}"
        return f"{settings.MONEDA} {obj.precio_minimo} – {obj.precio_maximo}"

    @admin.display(description="variantes", ordering="total_variantes")
    def cantidad_variantes(self, obj):
        return obj.total_variantes
