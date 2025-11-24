from django.shortcuts import render,get_object_or_404,redirect
from .models import Subreddit,Moderator,Topic,Belong,Subscriber
from post_app.models import Post, RegularPost, PollPost, Option, Choose, Vote, VoteOn
from .forms import SubredditForm
from auth_app.models import User
from django.contrib.auth.decorators import login_required

# Create your views here.
def profile(request, name):
    subreddit = get_object_or_404(Subreddit, name=name)
    
    subscribers = Subscriber.objects.filter(subreddit=subreddit)
    moderators = Moderator.objects.filter(subreddit=subreddit)
    topics = Topic.objects.filter(belong__subreddit=subreddit).distinct()
    same_topic_subreddits = Subreddit.objects.filter(belong__topic__in=topics).exclude(id=subreddit.id).distinct()
    is_moderator = Moderator.objects.filter(subreddit=subreddit, user=request.user).exists() if request.user.is_authenticated else False
    is_joined = Subscriber.objects.filter(subreddit=subreddit, user=request.user).exists() if request.user.is_authenticated else False
    
    posts = Post.objects.filter(subreddit=subreddit).order_by('-created_at')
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
    return render(request, 'subreddit_app/profile.html',{
        'subreddit':subreddit,
        'subscribers':subscribers,
        'moderators':moderators,
        'topics':topics,
        'same_topic_subreddits':same_topic_subreddits,
        'is_moderator':is_moderator,
        'is_joined':is_joined,
        'post_arr':post_arr,
    })

@login_required
def new_subreddit(request):
    if request.method == 'POST':
        form = SubredditForm(request.POST)
        if form.is_valid():
            subreddit = form.save(commit=False)
            if Subreddit.objects.filter(name=subreddit.name).exists():
                form.add_error('name', 'Subreddit with this name already exists.')
                return render(request, 'subreddit_app/new_subreddit.html', {'form': form})
            subreddit.user = request.user
            subreddit.save()
            moderator = Moderator(subreddit=subreddit, user=request.user)
            moderator.save()
            subscriver = Subscriber(subreddit=subreddit, user=request.user)
            subscriver.save()
            return redirect('subreddit_app:profile', name=subreddit.name)
    else:
        form = SubredditForm()
    return render(request, 'subreddit_app/new_subreddit.html',{
        'form':form
    })

@login_required
def join_subreddit(request, name):
    subreddit = get_object_or_404(Subreddit, name=name)
    try:
        subscriber = Subscriber(subreddit=subreddit, user=request.user)
        subscriber.save()
    except:
        pass
    return redirect('subreddit_app:profile', name=subreddit.name)


@login_required
def leave_subreddit(request, name):
    subreddit = get_object_or_404(Subreddit, name=name)
    try:
        subscriber = Subscriber.objects.get(subreddit=subreddit, user=request.user)
        subscriber.delete()
    except:
        pass
    return redirect('subreddit_app:profile', name=subreddit.name)

@login_required
def change_topic(request, name):
    subreddit = get_object_or_404(Subreddit, name=name)
    if not Moderator.objects.filter(subreddit__name=name, user=request.user).exists():
        return redirect('subreddit_app:profile', name=name)
    topics = Topic.objects.all()
    subreddit_topics = subreddit.belong_set.values_list('topic', flat=True)
    return render(request, 'subreddit_app/change_topic.html',{
        'topics':topics,
        'subreddit':subreddit,
        'subreddit_topics': list(subreddit_topics), 
    })

@login_required
def add_topic(request, name, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    subreddit = get_object_or_404(Subreddit, name=name)
    if not Moderator.objects.filter(subreddit=subreddit, user=request.user).exists():
        return redirect('subreddit_app:profile', name=name)
    try:
        belong = Belong(subreddit=subreddit, topic=topic)
        belong.save()
    except:
        pass
    return redirect('subreddit_app:change_topic', name=name)

@login_required
def remove_topic(request, name, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    subreddit = get_object_or_404(Subreddit, name=name)
    if not Moderator.objects.filter(subreddit=subreddit, user=request.user).exists():
        return redirect('subreddit_app:profile', name=name)
    try:
        belong = Belong.objects.get(subreddit=subreddit, topic=topic)
        belong.delete()
    except:
        pass
    return redirect('subreddit_app:change_topic', name=name)


def topic_page(request, topicname):
    topic = get_object_or_404(Topic, topicname=topicname)
    subreddits = Subreddit.objects.filter(belong__topic=topic).distinct()
    
    return render(request, 'subreddit_app/topic_page.html',{
        'topic':topic,
        'subreddits':subreddits,
    })