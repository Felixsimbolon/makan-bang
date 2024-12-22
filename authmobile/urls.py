from django.urls import path
from authmobile.views import  logout, register

app_name = 'authmobile'

urlpatterns = [
    path('logout/', logout, name='logout'),
    path('register/', register, name='register'),   
]