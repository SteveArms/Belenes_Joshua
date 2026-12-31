from django.db.models import Q

ADMINISTRADOR = "Administrador"
ENCARGADO_INVENTARIO = "Encargado de inventario"
ENCARGADO_CATALOGO = "Encargado de catálogo"
ENCARGADO_PEDIDOS = "Encargado de pedidos"

# Alias para escribir el rol en la terminal sin comillas ni tildes.
ALIAS = {
    "administrador": ADMINISTRADOR,
    "inventario": ENCARGADO_INVENTARIO,
    "catalogo": ENCARGADO_CATALOGO,
    "pedidos": ENCARGADO_PEDIDOS,
}

# Solo de lectura para todos los roles.
SOLO_LECTURA = {
    "inventario.movimientoinventario",
    "inventario.reservastock",
    "carrito.carrito",
    "carrito.itemcarrito",
    "facturacion.lineapedido",
    "facturacion.historialestadopedido",
    "facturacion.correlativopedido",
    "auditoria.registroauditoria",
}

# "app.*" son todos los permisos de la app; "app.codename" es uno concreto.
PERMISOS = {
    ADMINISTRADOR: [
        "catalogo.*",
        "inventario.*",
        "usuarios.*",
        "facturacion.*",
        "carrito.*",
        "auditoria.*",
        "contacto.*",
        "contenido.*",
    ],
    ENCARGADO_INVENTARIO: [
        "catalogo.view_categoria",
        "catalogo.view_producto",
        "catalogo.view_varianteproducto",
        "inventario.view_stock",
        "inventario.add_stock",
        "inventario.change_stock",
        "inventario.view_movimientoinventario",
        "inventario.view_reservastock",
    ],
    ENCARGADO_CATALOGO: [
        *(
            f"catalogo.{accion}_{modelo}"
            for modelo in ("categoria", "producto", "varianteproducto")
            for accion in ("view", "add", "change")
        ),
        "inventario.view_stock",
        *(
            f"contenido.{accion}_{modelo}"
            for modelo in ("valormarca", "pasoproceso", "materialtecnica", "cifra", "miembroequipo")
            for accion in ("view", "add", "change")
        ),
        "contenido.view_paginanosotros",
        "contenido.change_paginanosotros",
    ],
    ENCARGADO_PEDIDOS: [
        "facturacion.view_pedido",
        "facturacion.change_pedido",
        "facturacion.view_lineapedido",
        "facturacion.view_historialestadopedido",
        "facturacion.view_configuraciontienda",
        "contacto.view_mensajecontacto",
        "contacto.change_mensajecontacto",
    ],
}


def _es_solo_lectura_violada(permiso):
    accion = permiso.codename.split("_", 1)[0]
    modelo = f"{permiso.content_type.app_label}.{permiso.content_type.model}"
    return modelo in SOLO_LECTURA and accion != "view"


def permisos_del_rol(Permission, rol):
    filtro = Q(pk__in=[])
    for permiso in PERMISOS[rol]:
        app, codename = permiso.split(".", 1)
        if codename == "*":
            filtro |= Q(content_type__app_label=app)
        else:
            filtro |= Q(content_type__app_label=app, codename=codename)
    permisos = Permission.objects.filter(filtro).select_related("content_type")
    return [permiso for permiso in permisos if not _es_solo_lectura_violada(permiso)]


def sincronizar_roles(Group, Permission):
    """Crea o actualiza los grupos; se puede ejecutar varias veces sin duplicar."""
    for rol in PERMISOS:
        grupo, _ = Group.objects.get_or_create(name=rol)
        grupo.permissions.set(permisos_del_rol(Permission, rol))


def resolver_rol(texto):
    texto = texto.strip()
    if texto.lower() in ALIAS:
        return ALIAS[texto.lower()]
    for rol in PERMISOS:
        if rol.lower() == texto.lower():
            return rol
    return None
