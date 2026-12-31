from django.contrib import admin
from django.shortcuts import redirect

from apps.auditoria.services import ip_de
from apps.contenido import services
from apps.contenido.models import (
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PaginaNosotros,
    PasoProceso,
    ValorMarca,
)
from apps.core.imagenes import miniatura


class ContenidoAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        services.guardar(obj, request.user.pk, ip_de(request))

    def delete_model(self, request, obj):
        services.eliminar(obj, request.user.pk, ip_de(request))

    def delete_queryset(self, request, queryset):
        for objeto in queryset:
            self.delete_model(request, objeto)


class ElementoAdmin(ContenidoAdmin):
    list_editable = ("orden", "activo")
    list_filter = ("activo",)


class ElementoConImagenAdmin(ElementoAdmin):
    readonly_fields = ("vista_previa",)

    @admin.display(description="imagen")
    def miniatura(self, obj):
        return miniatura(obj.imagen, lado=48)

    @admin.display(description="vista previa")
    def vista_previa(self, obj):
        return miniatura(obj.imagen, lado=160)


@admin.register(PaginaNosotros)
class PaginaNosotrosAdmin(ContenidoAdmin):
    readonly_fields = ("vista_previa", "fecha_actualizacion")
    fieldsets = (
        (
            "Portada",
            {
                "fields": (
                    "antetitulo",
                    "titulo",
                    "subtitulo",
                    "vista_previa",
                    "imagen_portada",
                    "texto_alternativo_portada",
                    "cita_destacada",
                    "autor_cita",
                )
            },
        ),
        (
            "Historia",
            {
                "fields": (
                    "antetitulo_historia",
                    "titulo_historia",
                    "subtitulo_historia",
                    "texto_historia",
                )
            },
        ),
        (
            "Proceso",
            {"fields": ("antetitulo_proceso", "titulo_proceso", "descripcion_proceso")},
        ),
        (
            "Misión, visión y valores",
            {
                "fields": (
                    "antetitulo_valores",
                    "titulo_valores",
                    "mision",
                    "vision",
                    "titulo_compromiso",
                    "texto_compromiso",
                )
            },
        ),
        ("Equipo", {"fields": ("antetitulo_equipo", "titulo_equipo", "descripcion_equipo")}),
        (
            "Llamada a la acción",
            {
                "fields": (
                    "antetitulo_llamada_accion",
                    "titulo_llamada_accion",
                    "texto_llamada_accion",
                    "puntos_llamada_accion",
                )
            },
        ),
        (None, {"fields": ("fecha_actualizacion",)}),
    )

    @admin.display(description="vista previa")
    def vista_previa(self, obj):
        return miniatura(obj.imagen_portada, lado=160)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        if self.has_view_or_change_permission(request):
            pagina = services.obtener_o_crear_pagina()
            return redirect("admin:contenido_paginanosotros_change", pagina.pk)
        return super().changelist_view(request, extra_context)


@admin.register(ValorMarca)
class ValorMarcaAdmin(ElementoAdmin):
    list_display = ("titulo", "icono", "orden", "activo")
    fields = ("titulo", "descripcion", "icono", "orden", "activo")


@admin.register(PasoProceso)
class PasoProcesoAdmin(ElementoConImagenAdmin):
    list_display = ("miniatura", "titulo", "orden", "activo")
    list_display_links = ("miniatura", "titulo")
    fields = (
        "antetitulo",
        "titulo",
        "descripcion",
        "vista_previa",
        "imagen",
        "texto_alternativo",
        "orden",
        "activo",
    )


@admin.register(MaterialTecnica)
class MaterialTecnicaAdmin(ElementoConImagenAdmin):
    list_display = ("miniatura", "titulo", "icono", "orden", "activo")
    list_display_links = ("miniatura", "titulo")
    fields = (
        "antetitulo",
        "titulo",
        "descripcion",
        "icono",
        "vista_previa",
        "imagen",
        "texto_alternativo",
        "orden",
        "activo",
    )


@admin.register(Cifra)
class CifraAdmin(ElementoAdmin):
    list_display = ("valor", "etiqueta", "ubicacion", "orden", "activo")
    list_filter = ("ubicacion", "activo")
    fields = ("ubicacion", "valor", "etiqueta", "descripcion", "orden", "activo")


@admin.register(MiembroEquipo)
class MiembroEquipoAdmin(ElementoConImagenAdmin):
    list_display = ("miniatura", "nombre", "cargo", "es_destacado", "orden", "activo")
    list_display_links = ("miniatura", "nombre")
    fields = (
        "nombre",
        "cargo",
        "biografia",
        "cita",
        "vista_previa",
        "imagen",
        "texto_alternativo",
        "es_destacado",
        "orden",
        "activo",
    )
