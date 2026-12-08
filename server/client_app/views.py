from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from .serializers import Client, ClientSerializer, Token
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status as s
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
# Create your views here.

class Register(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    
    def post(self, request):
        request_data = request.data.copy()
        new_client = ClientSerializer(
            data = request_data
        )
        new_client.is_valid(raise_exception=True)
        client_obj = new_client.save()
        login(request, client_obj)
        return Response(
            new_client.data,
            status=s.HTTP_201_CREATED
        )
        

class LogIn(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    
    def post(self, request):
        request_data = request.data.copy()
        email = request_data.get("email") #str
        password = request_data.get("password") #str
        # Client.objects.get(
        #   email = email,
        #   password = password  # doesn't resolve the hash
        # )
        user = authenticate(
            request, 
            email=email, 
            password=password # hashed values from db resolves them and checks against str
        )
        if not user:
            return Response("No user matching credential", status=s.HTTP_401_UNAUTHORIZED)
        # active login (starts the session) tracked by Django & sets the `last login` for a usr
        login(request, user)
        # Get a token (if it exists) or create a token(if it doesn't exist)
        Token.objects.get_or_create(user=user)
        return Response(ClientSerializer(user).data, status=s.HTTP_200_OK)
    

class LogOut(APIView):
    
    def post(self, request):
        user = request.user
        user.auth_token.delete()
        logout(request)
        return Response(status=s.HTTP_204_NO_CONTENT)


class Me(APIView):
    
    def get(self, request):
        return Response(ClientSerializer(request.user).data)
    
    def patch(self, request):
        ser = ClientSerializer(
            request.user,
            data = request.data,
            partial=True
        )
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)