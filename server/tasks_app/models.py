from django.db import models
from client_app.models import Client
from django.core.validators import RegexValidator


# Create your models here.
class Task(models.Model):
    client = models.ForeignKey(
        Client, 
        related_name='tasks', 
        on_delete=models.CASCADE
    )
    title = models.CharField()
    completed = models.BooleanField(default=False)