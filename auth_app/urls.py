from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm
app_name = 'auth_app'

urlpatterns = [
    path('login/',auth_views.LoginView.as_view(template_name='auth_app/login.html',authentication_form=LoginForm),name='login'),
    path('logout/', views.signout, name='logout'),
    path('signup/', views.signup, name='signup'),
    path('<str:username>/', views.profile, name='profile'),
]
