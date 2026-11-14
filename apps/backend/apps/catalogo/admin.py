from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet
from django.utils.html import format_html

from apps.catalogo.models import Categoria, ImagenProducto, Producto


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
    list_display = ("miniatura", "nombre", "orden", "es_destacada", "activa")
    list_display_links = ("miniatura", "nombre")
    list_editable = ("orden", "es_destacada", "activa")
    list_filter = ("es_destacada", "activa")
    search_fields = ("nombre",)
    prepopulated_fields = {"slug": ("nombre",)}
    readonly_fields = ("miniatura",)
    fields = (
        "nombre",
        "slug",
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
    inlines = [ImagenProductoInline]
    list_display = (
        "nombre",
        "categoria",
        "precio",
        "precio_anterior",
        "es_destacado",
        "activo",
        "disponible_desde",
        "disponible_hasta",
    )
    list_editable = ("es_destacado", "activo")
    list_filter = ("activo", "es_destacado", "categoria")
    search_fields = ("nombre",)
    autocomplete_fields = ("categoria",)
    prepopulated_fields = {"slug": ("nombre",)}
    readonly_fields = ("fecha_creacion", "fecha_actualizacion")
    fieldsets = (
        (None, {"fields": ("nombre", "slug", "categoria", "descripcion_corta", "descripcion")}),
        ("Precio", {"fields": ("precio", "precio_anterior")}),
        ("Visibilidad", {"fields": ("activo", "es_destacado")}),
        ("Temporada", {"fields": ("disponible_desde", "disponible_hasta")}),
        ("Fechas", {"fields": ("fecha_creacion", "fecha_actualizacion")}),
    )
