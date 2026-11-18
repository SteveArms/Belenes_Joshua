from django.urls import path

from apps.carrito import views

app_name = "carrito"

urlpatterns = [
    path("", views.CarritoView.as_view(), name="carrito"),
    path("items/", views.ItemsView.as_view(), name="items"),
    path("items/<int:item_id>/", views.ItemView.as_view(), name="item"),
]
