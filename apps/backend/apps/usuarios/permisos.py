from rest_framework.permissions import BasePermission

from apps.usuarios import services
from apps.usuarios.exceptions import SinPermiso


class TieneCapacidad(BasePermission):
    """
    Uso: permission_classes = (TieneCapacidad("pedidos.gestionar"),)
    Sin sesión responde 401; con sesión pero sin la capacidad, 403 "sin_permiso".
    """

    def __init__(self, capacidad):
        if capacidad not in services.CAPACIDADES:
            raise ValueError(f"La capacidad '{capacidad}' no existe.")
        self.capacidad = capacidad

    # DRF instancia cada elemento de permission_classes; así se puede pasar ya configurado.
    def __call__(self):
        return self

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated):
            return False
        if not services.tiene_capacidad(usuario, self.capacidad):
            raise SinPermiso()
        return True


class EsPersonal(BasePermission):
    """Cualquier miembro del personal de la tienda, sin importar su capacidad."""

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated):
            return False
        if not services.obtener_acceso(usuario).es_personal:
            raise SinPermiso()
        return True
