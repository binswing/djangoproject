from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth import logout
from .models import User
from post_app.models import Post,VoteOn,RegularPost,Option,PollPost,Choose
from .forms import SignupForm
# Create your views here.
def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(user=user).order_by('-created_at')
    post_arr = []
    for post in posts:
        user =  User.objects.get(id=post.user.id)
        upvotes_count = VoteOn.objects.filter(post=post, vote__votetype='upvote').count()
        downvotes_count = VoteOn.objects.filter(post=post, vote__votetype='downvote').count()

        if not request.user.is_authenticated:
            uservotetype = None
        else:
            try:
                user_vote = VoteOn.objects.get(post=post, vote__user=request.user)
                if user_vote.vote.votetype == 'upvote':
                    uservotetype = 'upvote'
                elif user_vote.vote.votetype == 'downvote':
                    uservotetype = 'downvote'
            except VoteOn.DoesNotExist:
                uservotetype = None
        
        if post.posttype == 'regular':
            posttype = 'regular'
            option_arr = None
            chosen_option_id = 0
            choose_count = 0
            tagname = RegularPost.objects.get(post=post).tag_name
        elif post.posttype == 'poll':
            posttype = 'poll'
            options = Option.objects.filter(poll=PollPost.objects.get(post=post))
            chosen_option_id = 0
            choose_count = 0
            tagname = None
            option_arr = []
            for option in options:
                option.optionnumber = Choose.objects.filter(option=option).count()
                choose_count+= option.optionnumber
                if request.user.is_authenticated:
                    if Choose.objects.filter(option=option, user=request.user).exists():
                        chosen_option_id = option.id
                option.save()
                option_arr.append({
                    'option_id':option.id,
                    'option_name':option.optionname,
                    'option_number':option.optionnumber,
                })
        
        # set filepath to None if it is empty
        if post.filepath:
            post_filepath_url = post.filepath.url
        else:
            post_filepath_url = None
        
        post_arr.append({
        #user
        'user_username':user.username,
        #post
        'post_id':post.id,
        'post_title':post.title,
        'post_content':post.content,
        'post_created_at':post.created_at,
        'post_filepath':post.filepath,
        'post_filepath_url':post_filepath_url,
        #upvotes and downvotes
        'upvotes_count': upvotes_count,
        'downvotes_count': downvotes_count,
        'uservotetype': uservotetype,
        'posttype':posttype,
        'tagname': tagname,
        #poll
        'option_arr':option_arr,
        'chosen_option_id': chosen_option_id,
        'choose_count': choose_count,
        })
    return render(request, 'auth_app/profile.html',{
        'user':user,
        'post_arr':post_arr,
    })

def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('/user/login/')
    else:
        form = SignupForm()
    return render(request, 'auth_app/signup.html',{
        'form':form
    })
    
def signout(request):
    logout(request)
    return redirect('/')

