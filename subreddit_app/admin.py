from django.contrib import admin
from .models import Subreddit,Moderator,Topic,Belong,Subscriber
# Register your models here.
admin.site.register(Subreddit)
admin.site.register(Moderator)
admin.site.register(Topic)
admin.site.register(Belong)
admin.site.register(Subscriber)