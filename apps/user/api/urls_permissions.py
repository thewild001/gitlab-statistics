from django.urls import include, re_path
from rest_framework import routers

from . import views

app_name = 'permission_api'


router = routers.DefaultRouter()
router.register(r'group', views.GroupViewSet)
router.register(r'permission', views.PermissionsViewSet)

urlpatterns = [
    re_path('', include(router.urls)),

]