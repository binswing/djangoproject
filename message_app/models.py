from django.db import models
from auth_app.models import User
# Create your models here.
class Message(models.Model):
    id = models.AutoField(primary_key=True, db_column='messageid')
    sender = models.ForeignKey(User, db_column='senderid', related_name="senderid_n",on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, db_column='receiverid', related_name="receiverid_n", on_delete=models.CASCADE)
    messagetime = models.DateTimeField(auto_now_add=True)
    content = models.TextField()
    filepath = models.ImageField(upload_to='message_images',blank=True, null=True)
    class Meta:
        db_table = 'message'
    def __str__(self):
        return f'Message {self.id} from {self.sender.username} to {self.receiver.username}'