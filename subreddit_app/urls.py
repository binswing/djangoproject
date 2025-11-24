from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
app_name = 'subreddit_app'

urlpatterns = [
    path('new/', views.new_subreddit, name='new_subreddit'),
    path('topic/<str:topicname>/', views.topic_page, name='topic_page'),
    path('<str:name>/', views.profile, name='profile'),
    path('<str:name>/join', views.join_subreddit, name='join_subreddit'),
    path('<str:name>/leave', views.leave_subreddit, name='leave_subreddit'),
    path('<str:name>/change_topic', views.change_topic, name='change_topic'),
    path('<str:name>/remove_topic/<int:topic_id>', views.remove_topic, name='remove_topic'),
    path('<str:name>/add_topic/<int:topic_id>', views.add_topic, name='add_topic'),

]
