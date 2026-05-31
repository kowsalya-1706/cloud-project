from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.home, name='home'),
    path('browse/', views.browse, name='browse'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/<str:username>/', views.profile_view, name='profile_username'),
    path('requests/', views.my_requests, name='requests'),
    path('connect/<int:user_id>/', views.send_request, name='send_request'),
    path('requests/<int:request_id>/<str:action>/', views.respond_request, name='respond_request'),
    path('register/', views.register, name='register'),
    path('search/', views.advanced_search, name='advanced_search'),
path('matches/', views.skill_matches, name='skill_matches'),
]