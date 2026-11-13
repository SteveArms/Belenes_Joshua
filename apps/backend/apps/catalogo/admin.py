from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from apps.catalogo.models import Categoria, ImagenProducto, Producto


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
    fields = ("imagen", "texto_alternativo", "orden", "es_principal")


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "orden", "es_destacada", "activa")
    list_editable = ("orden", "es_destacada", "activa")
    list_filter = ("es_destacada", "activa")
    search_fields = ("nombre",)
    prepopulated_fields = {"slug": ("nombre",)}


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
    search_fields = ("nombre", "descripcion")
    autocomplete_fields = ("categoria",)
    prepopulated_fields = {"slug": ("nombre",)}
    readonly_fields = ("fecha_creacion",)
    fieldsets = (
        (None, {"fields": ("nombre", "slug", "categoria", "descripcion")}),
        ("Precio", {"fields": ("precio", "precio_anterior")}),
        ("Visibilidad", {"fields": ("activo", "es_destacado")}),
        ("Temporada", {"fields": ("disponible_desde", "disponible_hasta")}),
        ("Fechas", {"fields": ("fecha_creacion",)}),
    )
