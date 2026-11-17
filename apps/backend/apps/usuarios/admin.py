from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm

from apps.usuarios.models import Direccion, Usuario


class UsuarioCreationForm(BaseUserCreationForm):
    class Meta:
        model = Usuario
        fields = ("email",)


class UsuarioChangeForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = "__all__"


class DireccionInline(admin.StackedInline):
    model = Direccion
    extra = 0


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioChangeForm
    add_form = UsuarioCreationForm
    inlines = [DireccionInline]

    list_display = ("email", "first_name", "last_name", "telefono", "is_staff", "fecha_creacion")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("email", "first_name", "last_name", "telefono")
    ordering = ("email",)
    readonly_fields = ("fecha_creacion", "last_login", "date_joined")

    def get_readonly_fields(self, request, obj=None):
        campos = super().get_readonly_fields(request, obj)
        if request.user.is_superuser:
            return campos
        # Sin esto, un Administrador podría darse permisos de superusuario.
        return (*campos, "is_superuser", "user_permissions")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Datos personales", {"fields": ("first_name", "last_name", "telefono")}),
        (
            "Permisos",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Fechas", {"fields": ("fecha_creacion", "last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2"),
            },
        ),
    )


@admin.register(Direccion)
class DireccionAdmin(admin.ModelAdmin):
    list_display = ("nombre_destinatario", "usuario", "ciudad", "departamento", "es_principal")
    list_filter = ("es_principal", "departamento")
    search_fields = ("nombre_destinatario", "direccion", "ciudad", "usuario__email")
    autocomplete_fields = ("usuario",)
