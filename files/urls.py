from django.urls import path
from . import views

app_name = 'files'

urlpatterns = [
    path('', views.file_inbox, name='inbox'),
    path('my-files/', views.my_files, name='my_files'),
    path('send/<str:username>/', views.send_file, name='send_file'),
]