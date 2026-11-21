from django.urls import path

from apps.panel.views import clientes, inventario, metricas, pedidos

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
    path("clientes/", clientes.ClientesView.as_view(), name="clientes"),
    path("clientes/<int:cliente_id>/", clientes.ClienteView.as_view(), name="cliente"),
]
