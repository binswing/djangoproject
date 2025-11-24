from django.db import models
from auth_app.models import User
from subreddit_app.models import Subreddit
# Create your models here.
class Post(models.Model):
    POST_TYPES = [
        ('regular', 'Regular Post'),
        ('poll', 'Poll Post'),
    ]

    id = models.AutoField(primary_key=True, db_column='postid')
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    content = models.TextField()
    posttype = models.CharField(
        max_length=50,
        choices=POST_TYPES,
        default='regular',
        db_default='regular',
        verbose_name='PostType'
    )

    subreddit = models.ForeignKey(Subreddit, db_column='subredditid', on_delete=models.CASCADE)
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    filepath = models.ImageField(upload_to='post_images',blank=True, null=True)
    class Meta:
        db_table = 'post'
        constraints = [
            models.CheckConstraint(
                check=models.Q(posttype__in=['regular', 'poll']),
                name='check_posttype'
            )
        ]
    def __str__(self):
        return f"'{self.user.username}' : '{self.title}''"

class RegularPost(models.Model):
    post = models.OneToOneField(Post, primary_key=True, db_column='postid', on_delete=models.CASCADE)
    tag_name = models.CharField(max_length=50,blank=True, null=True)
    class Meta:
        db_table = 'regular_post'
    def __str__(self):
        return self.post.__str__()

class PollPost(models.Model):
    post = models.OneToOneField(Post, primary_key=True, db_column='postid', on_delete=models.CASCADE)
    class Meta:
        db_table = 'poll_post'
    def __str__(self):
        return self.post.__str__()

class Option(models.Model):
    # pk = models.CompositePrimaryKey("id", "poll_id")
    id = models.AutoField(db_column='optionid', primary_key=True, unique=True)
    poll = models.ForeignKey(PollPost, db_column='pollid', on_delete=models.CASCADE)
    optionname = models.CharField(max_length=225)
    optionnumber = models.IntegerField(default=0,db_default=0)
    class Meta:
        db_table = 'option'
        unique_together = ('id', 'poll')
    def __str__(self):
        return f"'{self.poll.post.title}' : '{self.optionname}'"

class Choose(models.Model):
    # pk = models.CompositePrimaryKey("option_id", "user_id")
    option = models.ForeignKey(Option, db_column='optionid', on_delete=models.CASCADE)
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    class Meta:
        db_table = 'choose'
        unique_together = ('option', 'user')
    def __str__(self):
        return f"'{self.user.username}' : '{self.option.optionname}'"

class Comment(models.Model):
    # pk = models.CompositePrimaryKey("id", "post_id")
    id = models.AutoField(db_column='commentid', primary_key=True, unique=True)
    post = models.ForeignKey(Post, db_column='postid', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    content = models.TextField()
    parentcomment = models.ForeignKey('self', db_column='parentcommentid', default=None, db_default = None, blank=True, null=True, on_delete=models.CASCADE)
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    class Meta:
        db_table = 'comment'
        unique_together = ('id', 'post')
    def __str__(self):
        return f"'{self.user.username}' : '{self.content}'"

class Vote(models.Model):
    VOTE_TYPES = [
        ('upvote', 'Upvote'),
        ('downvote', 'Downvote'),
    ]

    # pk = models.CompositePrimaryKey("id", "user_id")
    id = models.AutoField(db_column='voteid', primary_key=True)
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    votetype = models.CharField(
        max_length=10,
        choices=VOTE_TYPES,
        default='upvote',
        db_default='upvote',
        verbose_name='VoteType'
    )
    class Meta:
        db_table = 'vote'
        unique_together = ('id', 'user')
        constraints = [
            models.CheckConstraint(
                check=models.Q(votetype__in=['upvote', 'downvote']),
                name='check_votetype'
            )
        ]
    def __str__(self):
        return f"'{self.user.username}' : '{self.votetype}'"

class VoteOn(models.Model):
    vote = models.OneToOneField(Vote, primary_key=True, db_column='voteid', on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, db_column='commentid', blank=True, null=True, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, db_column='postid', blank=True,null=True, on_delete=models.CASCADE)

    class Meta:
        db_table = 'vote_on'
    def __str__(self):
        return f"'{self.vote.user.username}' : '{self.post.title}' : '{self.vote.votetype}'"