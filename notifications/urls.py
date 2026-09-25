from django.urls import path

from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.NotificationListView.as_view(), name="list"),
    path("nao-lidas/", views.NotificationUnreadCountView.as_view(), name="unread_count"),
    path("<int:pk>/marcar-lida/", views.MarkAsReadView.as_view(), name="mark_as_read"),
    path("nova/", views.SendNotificationView.as_view(), name="send"),
]
