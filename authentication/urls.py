from django.urls import path
from authentication.views import *

app_name = 'authentication'

urlpatterns = [
    path("login/", login_user, name="login"),
    path('login-mobile/', login_mobile, name='login_mobile'), # ini ada diubah
    path("logout/", logout_user, name="logout"),
    path('register/', register, name='register'),
    path('logout-mobile/', logout, name='logout-mobile'),
    path('register-mobile/', register_mobile, name='register-mobile'),   
    path('status/', get_auth_status, name='get_auth_status'), 
]