from django.urls import path
from authmobile.views import login_mobile, logout, register

app_name = 'authmobile'

urlpatterns = [
    path('login_mobile/', login_mobile, name='login_mobile'),
    path('logout/', logout, name='logout'),
    path('register/', register, name='register'),   
]