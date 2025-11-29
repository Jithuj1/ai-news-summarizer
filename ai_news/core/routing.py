from django.urls import re_path
from core.consumers.news_consumer import NewsConsumer

websocket_urlpatterns = [
    re_path(r'ws/news/$', NewsConsumer.as_asgi()),
]

