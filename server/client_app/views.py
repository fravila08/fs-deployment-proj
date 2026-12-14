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
        token = new_client.data.get("token")
        del new_client.data["token"]
        response = Response(
            new_client.data,
            status=s.HTTP_201_CREATED
        )
        response.set_cookie(
            key="token",
            value=token,
            httponly=True,
            secure=True,
            samesite='Lax',
        )
        return response
        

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
        client_data = ClientSerializer(user)
        token = client_data.data.get("token")
        del client_data.data["token"]
        response = Response(
            client_data.data,
            status=s.HTTP_200_OK
        )
        response.set_cookie(
            key="token",
            value=token,
            httponly=True,
            secure=True,
            samesite='Lax',
        )
        return response
    

class LogOut(APIView):
    
    def post(self, request):
        user = request.user
        user.auth_token.delete()
        logout(request)
        response= Response(status=s.HTTP_204_NO_CONTENT)
        response.delete_cookie("token")
        return response


class Me(APIView):
    
    def get(self, request):
        try:
            return Response(ClientSerializer(request.user).data)
        except Exception as e:
            return Response(status=204)
    
    def patch(self, request):
        ser = ClientSerializer(
            request.user,
            data = request.data,
            partial=True
        )
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)