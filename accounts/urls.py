from django.urls import path
from .views import *

urlpatterns = [
    path('reg/', RegisterView, name='register'),
    path('login/', LoginView, name='login'),
    path('refresh/', RefreshView, name='refresh'),
    path('logout/', LogoutView , name='logout'),
]
