from django.contrib import admin
from .models import *
# Register your models here.
admin.site.register(Post)
admin.site.register(RegularPost)
admin.site.register(PollPost)
admin.site.register(Option)
admin.site.register(Choose)
admin.site.register(Comment)
admin.site.register(Vote)
admin.site.register(VoteOn)

