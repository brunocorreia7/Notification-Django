from asgiref.sync import async_to_sync
from celery import shared_task
from channels.layers import get_channel_layer
from django.contrib.auth import get_user_model

from .models import Notification

User = get_user_model()


def create_notifications_for_recipients(sender_id, recipient_ids, title, message, level="info"):
    channel_layer = get_channel_layer()
    created_ids = []

    for recipient_id in recipient_ids:
        notification = Notification.objects.create(
            recipient_id=recipient_id,
            created_by_id=sender_id,
            title=title,
            message=message,
            level=level,
        )
        created_ids.append(notification.id)

        payload = {
            "id": notification.id,
            "title": notification.title,
            "message": notification.message,
            "level": notification.level,
            "created_at": notification.created_at.isoformat(),
        }

        async_to_sync(channel_layer.group_send)(
            f"user_{recipient_id}",
            {"type": "notification.message", "payload": payload},
        )

    return created_ids


@shared_task
def send_notification_task(sender_id, recipient_ids, title, message, level="info"):
    """
    Equivalente ao Job `NovoAlerta implements ShouldQueue` do Laravel:
    roda em segundo plano (worker do Celery), grava no banco e depois
    publica o evento em tempo real para cada destinatário.
    """
    return create_notifications_for_recipients(
        sender_id=sender_id,
        recipient_ids=recipient_ids,
        title=title,
        message=message,
        level=level,
    )
