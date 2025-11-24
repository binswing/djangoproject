from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.
class User(AbstractUser):
    id = models.AutoField(primary_key=True, db_column='userid')
    email = models.EmailField(unique=True)
    password = models.CharField(
        max_length=128, 
        db_column='passwordhash',  # This changes the DB column name
        verbose_name='password'
    ) 
    date_joined = models.DateTimeField(auto_now_add=True,db_column='cakeday')
    is_superuser = models.BooleanField(
        default=False,
        db_default=False,
        verbose_name='superuser status',
        help_text='Designates that this user has all permissions without explicitly assigning them.'
    )
    
    # Override is_staff (default=False already)
    is_staff = models.BooleanField(
        default=False,
        db_default=False,
        verbose_name='staff status',
        help_text='Designates whether the user can log into the admin site.'
    )
    
    # Override is_active (default=True in AbstractUser, now set to False)
    is_active = models.BooleanField(
        default=True,
        db_default=True,
        verbose_name='active',
        help_text='Designates whether this user should be treated as active.'
    )
    karma = models.IntegerField(default=0,db_default=0, blank=True, null=True)
    lastusernamechange = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)
    # USERNAME_FIELD = 'email'
    # REQUIRED_FIELDS = ['username']  # Remove if you don't use usernames
    class Meta:
        db_table = 'user'