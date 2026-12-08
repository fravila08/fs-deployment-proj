from rest_framework.serializers import ModelSerializer
from .models import Task

class TaskSerializer(ModelSerializer):
    
    class Meta:
        model = Task
        fields = [ 'id', 'title', 'completed', 'client']
        extra_kwargs = {
            'client':{"write_only":True}
        }