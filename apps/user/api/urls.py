from django.urls import include, re_path, path
from rest_framework import routers

from . import views

app_name = 'user_api'


router = routers.DefaultRouter()
router.register(r'users', views.UserViewSet)

urlpatterns = [
    re_path('user/', include(router.urls)),
    

]