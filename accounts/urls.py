from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import EmailAuthenticationForm

app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=EmailAuthenticationForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),

    # Área administrativa da aplicação (/admin/usuarios), separada do /django-admin
    path("admin/usuarios/", views.AdminUserListView.as_view(), name="admin_users_list"),
    path(
        "admin/usuarios/novo/",
        views.AdminUserCreateView.as_view(),
        name="admin_users_create",
    ),
    path(
        "admin/usuarios/<int:pk>/editar/",
        views.AdminUserEditView.as_view(),
        name="admin_users_edit",
    ),
    path(
        "admin/usuarios/<int:pk>/excluir/",
        views.AdminUserDeleteView.as_view(),
        name="admin_users_delete",
    ),
]
