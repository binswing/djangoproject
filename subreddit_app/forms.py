from django import forms
from auth_app.models import User 
from .models import Subreddit

class SubredditForm(forms.ModelForm):
    class Meta:
        model = Subreddit
        fields = ['name', 'description'] 
    name = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Name',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    description = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Description',
        'class':'w-full py-4 px-5 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))     
