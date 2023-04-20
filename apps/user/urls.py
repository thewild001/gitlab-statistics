"""FoodChallenge URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from apps.user import views as user_views
from django.contrib.auth import views as auth_views
from django.views.generic.base import TemplateView

app_name='user'

urlpatterns = [
    
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login2.html'), name="login"),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name="logout"),
    
    path('accounts/password_reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset_form2.html'), name="password_reset"),
    path('accounts/password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done2.html')),

    path('accounts/password_change/', auth_views.PasswordChangeView.as_view(template_name='password_change_form.html'), name="password_change"),
    path('accounts/password_change/done/', auth_views.PasswordChangeView.as_view(template_name='password_change_done.html')),

    path('accounts/lock_screen/', TemplateView.as_view(template_name='registration/extra_lock2.html'), name="lock_screen"),
    path('accounts/register/', TemplateView.as_view(template_name='registration/register_user.html'), name="register"),
    path('accounts/register_user/', user_views.register_user, name="register_user"),

    #path('accounts/', include('django.contrib.auth.urls')),

    # path('user-list/', user_views.UserListView.as_view()), 
    
    

]