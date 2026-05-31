from django.urls import path
from . import views

app_name = 'videocall'

urlpatterns = [
    path('call/<str:username>/', views.call_room, name='call_room'),
]