from rest_framework.serializers import ModelSerializer, SerializerMethodField
from .models import Client, Token
from tasks_app.serializers import TaskSerializer


class ClientSerializer(ModelSerializer):
    token = SerializerMethodField()
    tasks = TaskSerializer(many=True, read_only=True)
    
    class Meta:
        model = Client
        fields = ['email', 'password', 'token', 'tasks'] 
        extra_kwargs = {
            "password": {"write_only":True},
            "token":{"read_only":True}
        }
        
    def update(self, client, validated_data):
        new_password = validated_data.pop("password", None)
        if new_password:
            client.set_password(new_password) # hashing onto db
        return super().update(client, validated_data)

        
    def create(self, validated_data):
        return Client.objects.create_user(**validated_data)
        
    def get_token(self, client):
        return client.auth_token.key
