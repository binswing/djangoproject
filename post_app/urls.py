from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
app_name = 'post_app'

urlpatterns = [
    path('index/<int:post_id>', views.index, name='index'),
    path('upvote_post/<int:post_id>', views.upvote_post, name='upvote_post'),
    path('downvote_post/<int:post_id>', views.downvote_post, name='downvote_post'),
    path('upvote_comment/<int:comment_id>', views.upvote_comment, name='upvote_comment'),
    path('downvote_comment/<int:comment_id>', views.downvote_comment, name='downvote_comment'),
    path('vote_poll/<int:post_id>', views.vote_poll, name='vote_poll'),
    path('submit/<str:type>', views.new_post, name='new_post'),
]
