import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"

        # Pull username from session (set by the join view)
        session = self.scope.get("session", {})
        self.username = session.get("username", "Anonymous")

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )
        await self.accept()

        # Announce arrival
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": f"{self.username} joined the room.",
                "username": "🔔 System",
                "is_system": True,
            },
        )

    async def disconnect(self, close_code):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": f"{self.username} left the room.",
                "username": "🔔 System",
                "is_system": True,
            },
        )
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name,
        )

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        message = data.get("message", "").strip()
        if not message:
            return

        # ✅ Save to database
        await self.save_message(self.room_name, self.username, message)

        # Broadcast to everyone in the room
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "username": self.username,
                "is_system": False,
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "username": event["username"],
            "is_system": event.get("is_system", False),
        }))

    # -------------------------------------------------------------------
    # DB helper — runs the ORM in a thread pool so it doesn't block async
    # -------------------------------------------------------------------
    @database_sync_to_async
    def save_message(self, room_slug, username, content):
        from .models import ChatRoom, Message
        from django.contrib.auth.models import User

        try:
            room = ChatRoom.objects.get(slug=room_slug)
        except ChatRoom.DoesNotExist:
            return

        # Try to find a matching auth user, fall back to None
        sender = User.objects.filter(username=username).first()

        Message.objects.create(
            room=room,
            sender=sender,       # None if guest username doesn't match any User
            content=content,
        )
