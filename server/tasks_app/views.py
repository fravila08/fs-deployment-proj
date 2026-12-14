from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response  
from rest_framework import status as s
from .serializers import TaskSerializer, Task
from django.shortcuts import get_object_or_404
from django.core.cache import cache

def task_list_key(user_id:int) -> str:
    return f"tasks:list:{user_id}"

def task_item_key(user_id:int, task_id:int) -> str:
    return f"tasks:item:{user_id}:{task_id}"
# Create your views here.
class AllTasks(APIView):
    
    def get(self, request):
        client = request.user # AnonymousUser || AbstractBaseUser
        key = task_list_key(request.user.id)
        data = cache.get(key)
        if not data:
            print("USING COMPUTE")
            tasks = client.tasks.all() # RLS 
            data = TaskSerializer(tasks, many=True).data # [{},{}]
            cache.set(key, data)
            
        return Response(
            data,
            status=s.HTTP_200_OK
        )
    
    def post(self, request):
        data = request.data.copy()
        data['client'] = request.user.id
        ser = TaskSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save()
        key = task_list_key(request.user.id)
        cache.delete(key)
        return Response(
            ser.data,
            status=s.HTTP_201_CREATED
        )


class ATask(APIView):
    
    def _invalidate_data(self, user_id, item_id):
        key1 = task_list_key(user_id)
        key2 = task_item_key(user_id, item_id)
        cache.delete_many([
            key1,
            key2
        ])
    
    def get(self, request, id):
        key = task_item_key(request.user.id, id)
        data = cache.get(key)
        if not data:
            task = get_object_or_404(request.user.tasks.all(), id=id)
            data = TaskSerializer(task).data
            cache.set(key, data)
        return Response(
            data,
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
        self._invalidate_data(request.user.id, id)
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
        self._invalidate_data(request.user.id, id)
        return Response(
            ser.data,
            status=s.HTTP_200_OK
        )
    
    def delete(self, request, id):
        task = get_object_or_404(request.user.tasks.all(), id=id)
        self._invalidate_data(request.user.id, id)
        task.delete()
        return Response(status=s.HTTP_204_NO_CONTENT)
