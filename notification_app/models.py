from django.db import models
from auth_app.models import User
from post_app.models import Post,Comment  

class Notification(models.Model):
    NOTIFIVATION_TYPES = [
        ('comment', 'Comment'),
        ('message', 'Message'),
    ]

    NOTIFIVATION_STATUS = [
        ('unread', 'Unread'),
        ('read', 'Read'),
        ('archived', 'Archived'),
    ]

    # pk = models.CompositePrimaryKey("notification_id", "notifier_id", "actor_id")
    id = models.AutoField(db_column='notificationid', primary_key=True, unique=True)
    notifier = models.ForeignKey(User, db_column='notifierid', on_delete=models.CASCADE, related_name='notifications_received')
    actor = models.ForeignKey(User,on_delete=models.CASCADE, db_column='actorid',related_name='notifications_sent')
    entity_type = models.CharField(
        max_length=10,
        choices=NOTIFIVATION_TYPES,
        default='comment',
        db_default='comment',
        verbose_name='notification_type'
    )
    entity_id = models.IntegerField()
    notificationstatus = models.CharField(
        max_length=10,
        choices=NOTIFIVATION_STATUS,
        default='unread',
        db_default='unread',
        verbose_name='notificationstatus'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notification'
        unique_together = ('id', 'notifier', 'actor')
        constraints = [
            models.CheckConstraint(
                check=models.Q(notificationstatus__in=['unread', 'read', 'archived']),
                name='check_notificationstatus'
            )
        ]

    def __str__(self):
        return f'Notification {self.notification_id} from {self.actor_id} to {self.notifier_id}'