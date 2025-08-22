# your_app/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ProcessDataConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'process_updates'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        print(f"WebSocket connected: {self.channel_name}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected: {self.channel_name}")

    async def process_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'process_update',
            'data': event['data']
        }))
