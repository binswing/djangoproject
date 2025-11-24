from django.shortcuts import render, get_object_or_404, redirect
from django.db import connection
from django.contrib.auth.decorators import user_passes_test
from post_app.models import Post, RegularPost, PollPost, Option, Choose, Vote, VoteOn
from auth_app.models import User
from subreddit_app.models import Subreddit, Moderator, Topic, Belong, Subscriber
from django.core.paginator import Paginator

def admin_check(user):
    return user.is_authenticated and user.is_staff 

# Create your views here.
def index(request):
    subreddit_arr = []
    if request.user.is_authenticated:
        subreddits = Subreddit.objects.filter(subscriber__user=request.user).distinct()
        for subreddit in subreddits:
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
            subreddit_arr.append({
                'subreddit_id':subreddit.id,
                'subreddit_name':subreddit.name,
                'post_arr':post_arr,
            })
    return render(request, 'core/index.html', {
        'page_name':'home',
        'subreddit_arr':subreddit_arr,
    })

@user_passes_test(admin_check)
def get_karma_by_user_in_each_subreddit_loop(request):
    username = request.GET.get('username', None)
    if username is None:
        return render(request, 'core/get_karma_by_user_in_each_subreddit_loop.html', {
            'error': 'Username is required.',
        })
    try:
        with connection.cursor() as cursor:
            cursor.callproc("get_karma_by_user_in_each_subreddit_loop", [username])
            return render(request, 'core/get_karma_by_user_in_each_subreddit_loop.html', {
                'username': username,
                'table': cursor.fetchall(),
            })
    except Exception as e:
        return render(request, 'core/get_karma_by_user_in_each_subreddit_loop.html', {
            'username': username,
            'error': str(e),
        })
    
@user_passes_test(admin_check)
def analyze_subreddit_function(request):
    p_start_date = request.GET.get('p_start_date', None)
    p_end_date = request.GET.get('p_end_date', None)
    p_min_engagement = request.GET.get('p_min_engagement', None)
    if p_start_date is None or p_end_date is None or p_min_engagement is None:
        return render(request, 'core/analyze_subreddit_function.html', {
            'error': 'field is required.',
        })
    try:
        with connection.cursor() as cursor:
            cursor.callproc("analyze_subreddit_function", [p_start_date, p_end_date, p_min_engagement])
            return render(request, 'core/analyze_subreddit_function.html', {
                'p_start_date': p_start_date,
                'p_end_date': p_end_date,
                'p_min_engagement': p_min_engagement,
                'table': cursor.fetchall(),
            })
    except Exception as e:
        return render(request, 'core/analyze_subreddit_function.html', {
                'p_start_date': p_start_date,
                'p_end_date': p_end_date,
                'p_min_engagement': p_min_engagement,
            'error': str(e),
        })
    
@user_passes_test(admin_check)
def analyze_report_statistics(request):
    p_start_date = request.GET.get('p_start_date', None)
    p_end_date = request.GET.get('p_end_date', None)
    if p_start_date is None or p_end_date is None:
        return render(request, 'core/analyze_report_statistics.html', {
            'error': 'field is required.',
        })
    try:
        with connection.cursor() as cursor:
            cursor.callproc("analyze_report_statistics", [p_start_date, p_end_date])
            return render(request, 'core/analyze_report_statistics.html', {
                'p_start_date': p_start_date,
                'p_end_date': p_end_date,
                'table': cursor.fetchall(),
            })
    except Exception as e:
        return render(request, 'core/analyze_report_statistics.html', {
            'p_start_date': p_start_date,
            'p_end_date': p_end_date,
            'error': str(e),
        })

@user_passes_test(admin_check)
def get_top_option_in_poll(request):
    pollid = request.GET.get('pollid', None)
    number_of_options = request.GET.get('number_of_options', None)
    if pollid is None or number_of_options is None:
        return render(request, 'core/get_top_option_in_poll.html', {
            'error': 'Option is required.',
        })
    try:
        with connection.cursor() as cursor:
            cursor.callproc("get_top_option_in_poll", [pollid, number_of_options])
            return render(request, 'core/get_top_option_in_poll.html', {
                'pollid': pollid,
                'number_of_options': number_of_options,
                'table': cursor.fetchall(),
            })
    except Exception as e:
        return render(request, 'core/get_top_option_in_poll.html', {
            'pollid': pollid,
            'number_of_options': number_of_options,
            'error': str(e),
        })
    
def topics(request):
    search = request.GET.get('search', None)
    page_number = request.GET.get('page', 1)
    
    if search:
        topics_list = Topic.objects.filter(topicname__icontains=search)
    else:
        topics_list = Topic.objects.all()
    
    paginator = Paginator(topics_list, 10)
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'core/topics.html', {
        'page_name': 'topics',
        'topics': page_obj,
        'search_query': search,
    })