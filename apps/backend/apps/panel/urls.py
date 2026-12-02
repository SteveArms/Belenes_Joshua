from django.urls import path

from apps.panel.views import catalogo, clientes, contacto, inventario, metricas, pedidos

app_name = "panel"

urlpatterns = [
    path("metricas/", metricas.MetricasView.as_view(), name="metricas"),
    path("pedidos/", pedidos.PedidosView.as_view(), name="pedidos"),
    path("pedidos/<str:codigo>/", pedidos.PedidoView.as_view(), name="pedido"),
    path(
        "pedidos/<str:codigo>/estado/",
        pedidos.CambiarEstadoView.as_view(),
        name="pedido_estado",
    ),
    path("inventario/", inventario.StockView.as_view(), name="inventario"),
    path("inventario/resumen/", inventario.ResumenView.as_view(), name="inventario_resumen"),
    path(
        "inventario/movimientos/",
        inventario.MovimientosView.as_view(),
        name="inventario_movimientos",
    ),
    path("inventario/entradas/", inventario.EntradasView.as_view(), name="inventario_entradas"),
    path("inventario/ajustes/", inventario.AjustesView.as_view(), name="inventario_ajustes"),
    path(
        "inventario/<int:variante_id>/umbral/",
        inventario.UmbralView.as_view(),
        name="inventario_umbral",
    ),
    path("catalogo/categorias/", catalogo.CategoriasView.as_view(), name="categorias"),
    path(
        "catalogo/categorias/<int:categoria_id>/",
        catalogo.CategoriaView.as_view(),
        name="categoria",
    ),
    path("catalogo/productos/", catalogo.ProductosView.as_view(), name="productos"),
    path(
        "catalogo/productos/resumen/",
        catalogo.ResumenProductosView.as_view(),
        name="productos_resumen",
    ),
    path(
        "catalogo/productos/<int:producto_id>/",
        catalogo.ProductoView.as_view(),
        name="producto",
    ),
    path(
        "catalogo/productos/<int:producto_id>/variantes/",
        catalogo.VariantesView.as_view(),
        name="variantes",
    ),
    path(
        "catalogo/productos/<int:producto_id>/variantes/orden/",
        catalogo.OrdenVariantesView.as_view(),
        name="variantes_orden",
    ),
    path(
        "catalogo/productos/<int:producto_id>/variantes/<int:variante_id>/",
        catalogo.VarianteView.as_view(),
        name="variante",
    ),
    path(
        "catalogo/productos/<int:producto_id>/imagenes/",
        catalogo.ImagenesView.as_view(),
        name="imagenes",
    ),
    path(
        "catalogo/productos/<int:producto_id>/imagenes/orden/",
        catalogo.OrdenImagenesView.as_view(),
        name="imagenes_orden",
    ),
    path(
        "catalogo/productos/<int:producto_id>/imagenes/<int:imagen_id>/",
        catalogo.ImagenView.as_view(),
        name="imagen",
    ),
    path("clientes/", clientes.ClientesView.as_view(), name="clientes"),
    path("clientes/<int:cliente_id>/", clientes.ClienteView.as_view(), name="cliente"),
    path("contacto/", contacto.MensajesView.as_view(), name="mensajes"),
    path("contacto/resumen/", contacto.ResumenView.as_view(), name="mensajes_resumen"),
    path("contacto/<int:mensaje_id>/", contacto.MensajeView.as_view(), name="mensaje"),
    path(
        "contacto/<int:mensaje_id>/abrir/",
        contacto.AbrirMensajeView.as_view(),
        name="mensaje_abrir",
    ),
    path(
        "contacto/<int:mensaje_id>/estado/",
        contacto.EstadoMensajeView.as_view(),
        name="mensaje_estado",
    ),
]
