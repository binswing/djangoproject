from django.db import models
from auth_app.models import User
# Create your models here.

class Subreddit(models.Model):
    id = models.AutoField(primary_key=True, db_column='subredditid')
    created_at = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=50)
    description = models.TextField()
    user = models.ForeignKey(User, db_column='founderid', on_delete=models.CASCADE)
    class Meta:
        db_table = 'subreddit'
    def __str__(self):
        return self.name

class Subscriber(models.Model):
    # pk = models.CompositePrimaryKey("user_id", "subreddit_id")
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    subreddit = models.ForeignKey(Subreddit, db_column='subredditid', on_delete=models.CASCADE)
    class Meta:
        db_table = 'subscriber'
        unique_together = ('user', 'subreddit')
    def __str__(self):
        return f"'{self.user.username}' subscribed to '{self.subreddit.name}'"

class Moderator(models.Model):
    subreddit = models.ForeignKey(Subreddit, db_column='subredditid', on_delete=models.CASCADE)
    user = models.ForeignKey(User, db_column='userid', on_delete=models.CASCADE)
    # pk = models.CompositePrimaryKey("subreddit_id", "user_id")
    class Meta:
        db_table = 'moderator'
        unique_together = ('subreddit', 'user')
    def __str__(self):
        return f"Moderator:'{self.user.username}' of '{self.subreddit.name}'"
    
class Topic(models.Model):
    id = models.AutoField(primary_key=True, db_column='topicid')
    topicname = models.CharField(max_length=50,unique=True)
    class Meta:
        db_table = 'topic'
    def __str__(self):
        return self.topicname

class Belong(models.Model): 
    # pk = models.CompositePrimaryKey("subreddit_id", "topic_id")
    subreddit = models.ForeignKey(Subreddit, db_column='subredditid', on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, db_column='topicid', on_delete=models.CASCADE)
    unique_together = ('subreddit', 'topic')
    class Meta:
        db_table = 'belong'
    def __str__(self):
        return f"'{self.subreddit.name}' belongs to '{self.topic.topicname}'"