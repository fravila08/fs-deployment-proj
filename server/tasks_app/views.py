from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response  
from rest_framework import status as s
from .serializers import TaskSerializer, Task
from django.shortcuts import get_object_or_404

# Create your views here.
class AllTasks(APIView):
    
    def get(self, request):
        client = request.user # AnonymousUser || AbstractBaseUser
        tasks = client.tasks.all() # RLS 
        return Response(
            TaskSerializer(tasks, many=True).data,
            status=s.HTTP_200_OK
        )
    
    def post(self, request):
        data = request.data.copy()
        data['client'] = request.user.id
        ser = TaskSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(
            ser.data,
            status=s.HTTP_201_CREATED
        )


class ATask(APIView):
    
    def get(self, request, id):
        task = get_object_or_404(request.user.tasks.all(), id=id)
        return Response(
            TaskSerializer(task).data,
            status=s.HTTP_200_OK
        )
    
    def put(self, request, id):
        task = get_object_or_404(request.user.tasks.all(), id=id)
        data = request.data.copy()
        data['client'] = request.user.id
        ser = TaskSerializer(
            task,
            data=data,
        )
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(
            ser.data,
            status=s.HTTP_200_OK
        )
    
    def patch(self, request, id):
        task = get_object_or_404(request.user.tasks.all(), id=id)
        data = request.data.copy()# {'client': 3}
        data['client'] = request.user.id # 6
        ser = TaskSerializer(
            task,
            data=data,
            partial=True
        )
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(
            ser.data,
            status=s.HTTP_200_OK
        )
    
    def delete(self, request, id):
        task = get_object_or_404(request.user.tasks.all(), id=id)
        task.delete()
        return Response(status=s.HTTP_204_NO_CONTENT)
