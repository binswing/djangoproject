from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
app_name = 'message_app'

urlpatterns = [
    path('', views.message, name='message'),
    path('<int:user_id>', views.chat, name='chat'),
]
