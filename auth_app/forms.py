from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from auth_app.models import User 

class LoginForm(AuthenticationForm):
    class Meta:
        model = User
    username = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Username',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Password',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))

class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = {'username','email','password1','password2'}
    
    username = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Username',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'placeholder': 'Email address',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Password',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Repeat password',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))