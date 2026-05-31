from django.urls import re_path
from chat import consumers as chat_consumers
from videocall import consumers as video_consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_name>[^/]+)/$', chat_consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/call/(?P<room_name>[^/]+)/$', video_consumers.CallConsumer.as_asgi()),
]