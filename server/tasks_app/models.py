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
    title = models.CharField(
        validators=[
            RegexValidator(r'^([A-Z][a-z]+ ?)+$')
        ]
    )
    completed = models.BooleanField(default=False)