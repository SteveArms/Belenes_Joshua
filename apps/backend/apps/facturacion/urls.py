from django.urls import path

from apps.facturacion import views

app_name = "facturacion"

urlpatterns = [
    path("configuracion/", views.ConfiguracionView.as_view(), name="configuracion"),
    path("cotizacion/", views.CotizacionView.as_view(), name="cotizacion"),
    path("pedidos/", views.PedidosView.as_view(), name="pedidos"),
    path("pedidos/<str:codigo>/", views.PedidoPorTokenView.as_view(), name="pedido"),
    path("mis-pedidos/", views.MisPedidosView.as_view(), name="mis_pedidos"),
    path("mis-pedidos/<str:codigo>/", views.MiPedidoView.as_view(), name="mi_pedido"),
]
