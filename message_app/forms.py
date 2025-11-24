from django import forms
from auth_app.models import User 
from .models import Message

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content','filepath'] 

    content = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Content',
        'class': 'w-full py-2 px-5 text-white bg-gray-800 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500',
    })) 
    filepath = forms.ImageField(required=False, widget=forms.FileInput(attrs={
        'class': 'hidden',  # Hide the default file input
        'id': 'file-upload',  # Add an ID for the input
    }))

