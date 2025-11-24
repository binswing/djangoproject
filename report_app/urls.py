from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
app_name = 'report_app'

urlpatterns = [
    path('post/<int:post_id>/', views.postreport, name='post_report'),
]
