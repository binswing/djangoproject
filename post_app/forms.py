from django import forms
from django.forms import modelformset_factory
from auth_app.models import User 
from .models import Post,RegularPost,PollPost,Option,Choose,Comment,Vote,VoteOn
from subreddit_app.models import Subreddit,Subscriber, Moderator, Topic

class NewPostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'subreddit','filepath'] 
    def __init__(self, userid,*args, **kwargs):
        super(NewPostForm, self).__init__(*args, **kwargs)
        self.fields['subreddit'].queryset = Subreddit.objects.filter(subscriber__user_id=userid)
        self.fields['subreddit'].label_from_instance = lambda obj: f"r/{obj.name}"
    title = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Title',
        'class':'w-full py-4 px-5 text-white bg-gray-800 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))
    content = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'Content',
        'class': 'w-full py-4 px-5 text-white bg-gray-800 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500',
        'rows': 2,  
        'style': 'resize: vertical;'
    })) 
    subreddit = forms.ModelChoiceField(queryset=User.objects.none(), empty_label='Select your subreddit', widget=forms.Select(attrs={
        'class':'w-1/2 py-4 px-5 text-white bg-gray-800 font-semibold rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))  
    filepath = forms.ImageField(required=False, widget=forms.FileInput(attrs={
        'class':'w-full py-4 px-5 text-white bg-gray-800 rounded-2xl'
    }))

class NewRegularPostForm(forms.ModelForm):
    class Meta:
        model = RegularPost
        fields = ['tag_name'] 
        exclude = ('primary',)
    tag_name = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Tag Name',
        'class':'w-full py-4 px-5 text-white bg-gray-800 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
    }))

class NewPollPostForm(forms.ModelForm):
    class Meta:
        model = PollPost
        fields = [] 
        exclude = ('primary',)

OptionFormSet = modelformset_factory(
    Option,
    fields=('optionname',),
    extra=2,  # Default to 3 options
    widgets={
        'optionname': forms.TextInput(attrs={
            'class': 'w-full py-4 px-5 text-white bg-gray-800 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500',
            
            'placeholder': 'Option name',
        }),
    }
)
class NewCommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content'] 
        exclude = ('primary',)
    content = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'w-full bg-gray-800 text-white mt-1 focus:outline-none focus:ring-2 focus:ring-blue-500',
        'rows': 2,  
        'style': 'resize: vertical;',
        'placeholder': 'Write your comment',
    }))

