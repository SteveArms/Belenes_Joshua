from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.usuarios import views

app_name = "usuarios"

router = SimpleRouter()
router.register("direcciones", views.DireccionViewSet, basename="direccion")

urlpatterns = [
    path("csrf/", views.CSRFView.as_view(), name="csrf"),
    path("registro/", views.RegistroView.as_view(), name="registro"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("token/refresh/", views.TokenRefreshView.as_view(), name="token_refresh"),
    path("token/logout/", views.LogoutView.as_view(), name="logout"),
    path("yo/", views.YoView.as_view(), name="yo"),
    path("perfil/", views.PerfilView.as_view(), name="perfil"),
    path("cambiar-password/", views.CambiarPasswordView.as_view(), name="cambiar_password"),
    *router.urls,
]
