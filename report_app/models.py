from django.db import models
from auth_app.models import User
from post_app.models import Post,Comment  

# Create your models here.
class Report(models.Model):
    STATUSES = [
        ('pending', 'Pending Report'),
        ('resolved', 'Resolved Report'),
        ('rejected', 'Rejected Report'),
    ]
    id = models.AutoField(db_column='reportid', primary_key=True, unique=True)
    reporter = models.ForeignKey(User, db_column='reporterid', on_delete=models.CASCADE)
    content = models.TextField()
    reportdate = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=50,
        choices=STATUSES,
        default='regular',
        db_default='regular',
        verbose_name='Status'
    )
    class Meta:
        db_table = 'report'
        constraints = [
            models.CheckConstraint(
                check=models.Q(status__in=['pending', 'resolved', 'rejected']),
                name='check_status'
            )
        ]


class ReportPost(models.Model):
    report = models.OneToOneField(Report, db_column='reportid', on_delete=models.CASCADE, primary_key=True)
    post = models.ForeignKey(Post, db_column='postid', on_delete=models.CASCADE)
    reason = models.TextField()

    class Meta:
        db_table = 'report_post'


class ReportUser(models.Model):
    report = models.OneToOneField(Report, db_column='reportid', on_delete=models.CASCADE, primary_key=True)
    userreported = models.ForeignKey(User, db_column='userreportedid', on_delete=models.CASCADE)

    class Meta:
        db_table = 'report_user'


class ReportComment(models.Model):
    SENTIMENTTYPE = [
        ('positive', 'Positive Report'),
        ('negative', 'Negative Report'),
        ('neutral', 'Neutral Report'),
    ]
    report = models.OneToOneField(Report, db_column='reportid', on_delete=models.CASCADE, primary_key=True)
    comment = models.ForeignKey(Comment, db_column='commentid', on_delete=models.CASCADE)
    sentiment = models.TextField(
        choices=SENTIMENTTYPE,
        default='neutral',
        db_default='neutral',
        verbose_name='SentimentType'
    )

    class Meta:
        db_table = 'report_comment'
        constraints = [
            models.CheckConstraint(
                check=models.Q(sentiment__in=['positive', 'negative', 'neutral']),
                name='check_sentiment'
            )
        ]