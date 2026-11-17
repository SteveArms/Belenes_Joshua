from rest_framework.permissions import BasePermission

GESTIONAR_STOCK = "inventario.change_stock"


class GestionaInventario(BasePermission):
    """Exige el permiso de gestionar stock y los `permisos_extra` que declare la vista."""

    message = "No tienes permiso para gestionar el inventario."

    def has_permission(self, request, view):
        usuario = request.user
        permisos = (GESTIONAR_STOCK, *getattr(view, "permisos_extra", ()))
        return bool(usuario and usuario.is_authenticated and usuario.has_perms(permisos))
