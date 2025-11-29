import json
from channels.generic.websocket import AsyncWebsocketConsumer


class NewsConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for news summarization updates.
    Handles connections to the 'news_broadcast' group.
    """

    async def connect(self):
        """
        Handle WebSocket connection.
        Add user to 'news_broadcast' group.
        """
        # Add to news_broadcast group
        await self.channel_layer.group_add(
            'news_broadcast',
            self.channel_name
        )
        
        # Accept the connection
        await self.accept()
        
    async def disconnect(self, close_code):
        """
        Handle WebSocket disconnection.
        Remove user from 'news_broadcast' group.
        """
        # Remove from news_broadcast group
        await self.channel_layer.group_discard(
            'news_broadcast',
            self.channel_name
        )

    async def send_news_update(self, event):
        """
        Receive message from channel layer and send to WebSocket.
        This method is called when a message is sent to the 'news_broadcast' group.
        
        Args:
            event: Dictionary containing 'message' key with the update data
        """
        message = event.get('message', {})
        
        # Send message to WebSocket
        await self.send(text_data=json.dumps(message))

