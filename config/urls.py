from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),  # painel nativo do Django (staff), separado do /admin/usuarios da aplicação
    path("", include("accounts.urls")),
    path("notificacoes/", include("notifications.urls")),
]
