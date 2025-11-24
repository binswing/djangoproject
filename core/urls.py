from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('topics', views.topics, name='topics'),
    path('get_karma_by_user_in_each_subreddit_loop/', views.get_karma_by_user_in_each_subreddit_loop, name='get_karma_by_user_in_each_subreddit_loop'),
    path('analyze_subreddit_function/', views.analyze_subreddit_function, name='analyze_subreddit_function'),
    path('get_top_option_in_poll/', views.get_top_option_in_poll, name='get_top_option_in_poll'),
    path('analyze_report_statistics/', views.analyze_report_statistics, name='analyze_report_statistics'),
]
