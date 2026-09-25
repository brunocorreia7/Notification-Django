import json

from channels.generic.websocket import AsyncWebsocketConsumer


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    Cada usuário autenticado entra no grupo `user_<id>`, que é PRIVADO —
    só o próprio backend (via Celery/tasks.py) publica mensagens nele.
    Equivalente ao canal privado `App.Models.User.{id}` do Laravel Echo.
    """

    async def connect(self):
        user = self.scope.get("user")

        if user is None or not user.is_authenticated:
            # Recusa a conexão de quem não está logado — nunca aceitar e
            # fechar depois, para não vazar nenhuma informação.
            await self.close(code=4001)
            return

        self.group_name = f"user_{user.id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def notification_message(self, event):
        """Handler chamado quando alguém faz group_send(type='notification.message')."""
        await self.send(text_data=json.dumps(event["payload"]))
