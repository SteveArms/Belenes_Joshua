from django.urls import path

from apps.usuarios import views

app_name = "usuarios"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("token/refresh/", views.TokenRefreshView.as_view(), name="token_refresh"),
    path("token/logout/", views.LogoutView.as_view(), name="logout"),
    path("yo/", views.YoView.as_view(), name="yo"),
]
