from django.urls import path
from .views import Register, LogOut, LogIn, Me

urlpatterns = [
    path("register/", Register.as_view()),
    path("logout/", LogOut.as_view()),
    path("login/", LogIn.as_view()),
    path("me/", Me.as_view())
]
