"""
Interfaz pública del módulo usuarios (Registro, login, perfiles y direcciones).

Otros módulos solo deben comunicarse con usuarios a través de las funciones
definidas aquí, nunca importando sus modelos directamente.
"""

from django.db import transaction

from apps.usuarios.models import Direccion


@transaction.atomic
def marcar_direccion_principal(usuario_id, direccion_id):
    """
    Marca una dirección del usuario como principal y desmarca la anterior.

    Bloquea las direcciones del usuario mientras dura la operación para que dos
    peticiones simultáneas no dejen dos direcciones principales.
    Lanza Direccion.DoesNotExist si la dirección no pertenece al usuario.
    """
    direcciones = Direccion.objects.filter(usuario_id=usuario_id)
    # Evaluar la consulta bloquea todas las filas del usuario, no solo la elegida.
    bloqueadas = {d.pk: d for d in direcciones.select_for_update()}
    direccion = bloqueadas.get(direccion_id)
    if direccion is None:
        raise Direccion.DoesNotExist("La dirección no existe o no pertenece al usuario.")
    if direccion.es_principal:
        return direccion

    direcciones.filter(es_principal=True).update(es_principal=False)
    direccion.es_principal = True
    direccion.save(update_fields=["es_principal"])
    return direccion
