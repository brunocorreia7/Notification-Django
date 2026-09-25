from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "recipient", "created_by", "level", "created_at", "read_at")
    list_filter = ("level", "created_at")
    search_fields = ("title", "message", "recipient__username")
    readonly_fields = [f.name for f in Notification._meta.fields]

    def has_add_permission(self, request):
        # Envio de notificações deve passar pelo fluxo /notificacoes/nova (com fila + WS)
        return False
