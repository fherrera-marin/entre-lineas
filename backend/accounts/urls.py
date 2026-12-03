from django.urls import path
from .views import RegisterView, WriterView, ProfileView

from django.contrib.auth import views as auth_views
# accounts/urls.py
app_name = "accounts"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("zona-redactores/", WriterView.as_view(), name="zona-redactores"),
    path("profile/", ProfileView.as_view(), name="profile"),
]