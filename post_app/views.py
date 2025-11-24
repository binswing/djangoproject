from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Comment, RegularPost, PollPost, Option, Choose, Vote, VoteOn
from subreddit_app.models import Subreddit,Subscriber, Moderator, Topic
from auth_app.models import User
from .forms import NewPostForm, NewRegularPostForm, NewPollPostForm, OptionFormSet, NewCommentForm
from django.contrib.auth.decorators import login_required
from django.db import connection
import pprint
# Create your views here.
def index(request, post_id):
    post = get_object_or_404(Post,id=post_id)
    user =  User.objects.get(id=post.user.id)
    comments = Comment.objects.filter(post=post)
    subreddit = get_object_or_404(Subreddit, id=post.subreddit.id)
    subscribers = Subscriber.objects.filter(subreddit=subreddit)
    moderators = Moderator.objects.filter(subreddit=subreddit)
    topics = Topic.objects.filter(belong__subreddit=subreddit).distinct()
    same_topic_subreddits = Subreddit.objects.filter(belong__topic__in=topics).exclude(id=subreddit.id).distinct()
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
    table = None
    if post.posttype == 'regular':
        posttype = 'regular'
        options = None
        chosen_option_id = 0
        choose_count = 0
        tagname = RegularPost.objects.get(post=post).tag_name
    elif post.posttype == 'poll':
        posttype = 'poll'
        options = Option.objects.filter(poll=PollPost.objects.get(post=post)).order_by('-optionnumber')
        chosen_option_id = 0
        choose_count = 0
        tagname = None
            
        for option in options:
            option.optionnumber = Choose.objects.filter(option=option).count()
            choose_count+= option.optionnumber
            if request.user.is_authenticated:
                if Choose.objects.filter(option=option, user=request.user).exists():
                    chosen_option_id = option.id
            option.save()
            
    
    #comment
    parent_comments = Comment.objects.filter(post=post, parentcomment=None).order_by('-created_at')
    parent_comment_arr = []
    for parent_comment in parent_comments:
        if not request.user.is_authenticated:
            parentcomment_uservotetype = None
        else:
            try:
                parentcomment_user_vote = VoteOn.objects.get(comment=parent_comment, vote__user=request.user)
                if parentcomment_user_vote.vote.votetype == 'upvote':
                    parentcomment_uservotetype = 'upvote'
                elif parentcomment_user_vote.vote.votetype == 'downvote':
                    parentcomment_uservotetype = 'downvote'
            except VoteOn.DoesNotExist:
                parentcomment_uservotetype = None
        
        subcomments = Comment.objects.filter(post=post, parentcomment=parent_comment).order_by('created_at')
        subcomment_arr = []
        for subcomment in subcomments:
            if not request.user.is_authenticated:
                subcomment_uservotetype = None
            else:
                try:
                    subcomment_uservotetype = VoteOn.objects.get(comment=subcomment, vote__user=request.user)
                    if subcomment_uservotetype.vote.votetype == 'upvote':
                        subcomment_uservotetype = 'upvote'
                    elif subcomment_uservotetype.vote.votetype == 'downvote':
                        subcomment_uservotetype = 'downvote'
                except VoteOn.DoesNotExist:
                    subcomment_uservotetype = None
            subcomment_arr.append({
                'subcomment_id': subcomment.id,
                'subcomment_content': subcomment.content,
                'subcomment_created_at': subcomment.created_at,
                'user_username': User.objects.get(id=subcomment.user.id),
                'upvotes_count': VoteOn.objects.filter(comment=subcomment, vote__votetype='upvote').count(),
                'downvotes_count': VoteOn.objects.filter(comment=subcomment, vote__votetype='downvote').count(),
                'subcomment_uservotetype': subcomment_uservotetype,
            })
        parent_comment_arr.append({
            'parent_comment_id': parent_comment.id,
            'parent_comment_content': parent_comment.content,
            'parent_comment_created_at': parent_comment.created_at,
            'user_username': User.objects.get(id=parent_comment.user.id),
            'upvotes_count': VoteOn.objects.filter(comment=parent_comment, vote__votetype='upvote').count(),
            'downvotes_count': VoteOn.objects.filter(comment=parent_comment, vote__votetype='downvote').count(),
            'parentcomment_uservotetype': parentcomment_uservotetype,
            'subcomment_arr': subcomment_arr,
        })

    if request.method == 'POST':
        commentform = NewCommentForm(request.POST, prefix="comment")
        if commentform.is_valid():
            comment = commentform.save(commit=False)
            comment.post = post
            comment.user = request.user
            parent_comment_id = request.POST.get('parent_comment_id')
            if parent_comment_id:
                parent_comment = Comment.objects.get(id=parent_comment_id)
                comment.parentcomment = parent_comment
            comment.save()
            return redirect('post_app:index', post_id=post.id)
    else:   
        commentform = NewCommentForm(prefix="comment")

    return render(request, 'post_app/index.html',{
        'user':user,
        'subreddit':subreddit,
        'post':post,
        'comments':comments,
        'subscribers':subscribers,
        'moderators':moderators,
        'topics':topics,
        'same_topic_subreddits':same_topic_subreddits,
        'upvotes_count': upvotes_count,
        'downvotes_count': downvotes_count,
        'uservotetype': uservotetype,
        'posttype':posttype,
        'tagname': tagname,
        'options':options,
        'chosen_option_id': chosen_option_id,
        'choose_count': choose_count,
        'parent_comment_arr': parent_comment_arr,
        'commentform': commentform,
    })

@login_required
def new_post(request, type):
    if type == 'regular':
        if request.method == 'POST':
            postform = NewPostForm(request.user.id, request.POST, request.FILES, prefix = "primary")
            regularform = NewRegularPostForm(request.POST, prefix = "regular")
            if postform.is_valid() and regularform.is_valid():
                post = postform.save(commit=False)
                post.user = request.user
                post.posttype = 'regular'
                post.save()
                regular_post = regularform.save(commit=False)
                regular_post.post = post
                regular_post.save()
                return redirect('post_app:index', post_id=post.id)
        else:
            postform = NewPostForm(request.user.id, prefix="primary")
            regularform = NewRegularPostForm(prefix="regular")
        return render(request, 'post_app/new_regular_post.html',{
            'type':'regular',
            'postform':postform,
            'regularform':regularform,
        })
    elif type == 'poll':
        if request.method == 'POST':
            postform = NewPostForm(request.user.id, request.POST, request.FILES, prefix="primary")
            pollform = NewPollPostForm(request.POST, prefix="poll")
            optionformset = OptionFormSet(request.POST, queryset=Option.objects.none(), prefix="option")
            if postform.is_valid() and pollform.is_valid() and optionformset.is_valid():
                post = postform.save(commit=False)
                post.user = request.user
                post.posttype = 'poll'
                post.save()
                poll_post = pollform.save(commit=False)
                poll_post.post = post
                poll_post.save()
                for optionform in optionformset:
                    option = optionform.save(commit=False)
                    option.poll = poll_post
                    option.save()
                return redirect('post_app:index', post_id=post.id)
        else:
            postform = NewPostForm(request.user.id, prefix="primary")
            pollform = NewPollPostForm(prefix="poll")
            optionformset = OptionFormSet(queryset=Option.objects.none(), prefix="option")
        return render(request, 'post_app/new_poll_post.html', {
            'type': 'poll',
            'postform': postform,
            'pollform': pollform,
            'optionformset': optionformset,
        })
    else:
        return redirect('post_app:new_post', type='regular')

@login_required
def upvote_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    vote_ons = VoteOn.objects.filter(post=post)
    for vote_on in vote_ons:
        if vote_on.vote.user == request.user:
            if vote_on.vote.votetype == 'upvote':
                # Delete both VoteOn and Vote
                vote_on.delete()
            else:
                vote_on.vote.votetype = 'upvote'
                vote_on.vote.save()
            return redirect('post_app:index', post_id=post.id)
    vote = Vote(user=request.user, votetype='upvote')
    vote.save()
    vote_on = VoteOn(post=post, vote=vote)
    vote_on.save()
    return redirect('post_app:index', post_id=post.id)

@login_required
def downvote_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    vote_ons = VoteOn.objects.filter(post=post)
    for vote_on in vote_ons:
        if vote_on.vote.user == request.user:
            if vote_on.vote.votetype == 'downvote':
                # Delete both VoteOn and Vote
                vote_on.delete()
            else:
                vote_on.vote.votetype = 'downvote'
                vote_on.vote.save()
            return redirect('post_app:index', post_id=post.id)
    vote = Vote(user=request.user, votetype='downvote')
    vote.save()
    vote_on = VoteOn(post=post, vote=vote)
    vote_on.save()
    return redirect('post_app:index', post_id=post.id)

@login_required
def upvote_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    vote_ons = VoteOn.objects.filter(comment=comment)
    for vote_on in vote_ons:
        if vote_on.vote.user == request.user:
            if vote_on.vote.votetype == 'upvote':
                # Delete both VoteOn and Vote
                vote_on.delete()
            else:
                vote_on.vote.votetype = 'upvote'
                vote_on.vote.save()
            post = Post.objects.get(id=comment.post.id)
            return redirect('post_app:index', post_id=post.id)
    vote = Vote(user=request.user, votetype='upvote')
    vote.save()
    vote_on = VoteOn(comment=comment, vote=vote)
    vote_on.save()
    post = Post.objects.get(id=comment.post.id)
    return redirect('post_app:index', post_id=post.id)

@login_required
def downvote_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    vote_ons = VoteOn.objects.filter(comment=comment)
    for vote_on in vote_ons:
        if vote_on.vote.user == request.user:
            if vote_on.vote.votetype == 'downvote':
                # Delete both VoteOn and Vote
                vote_on.delete()
            else:
                vote_on.vote.votetype = 'downvote'
                vote_on.vote.save()
            post = Post.objects.get(id=comment.post.id)
            return redirect('post_app:index', post_id=post.id)
    vote = Vote(user=request.user, votetype='downvote')
    vote.save()
    vote_on = VoteOn(comment=comment, vote=vote)
    vote_on.save()
    post = Post.objects.get(id=comment.post.id)
    return redirect('post_app:index', post_id=post.id)

@login_required
def vote_poll(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    option_id = request.GET.get("option_id")  # Get the selected option ID from the query parameter
    if option_id:
        option = get_object_or_404(Option, id=option_id)
        # Remove existing vote for this user on this poll
        Choose.objects.filter(user=request.user, option__poll=option.poll).delete()
        # Add the new vote
        Choose.objects.create(user=request.user, option=option)
    return redirect('post_app:index', post_id=post.id)

