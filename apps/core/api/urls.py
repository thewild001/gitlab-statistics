from django.urls import include, re_path
from rest_framework import routers

from apps.core.api import views

app_name = 'core_api'


router = routers.DefaultRouter()
router.register(r'province', views.ProvinceViewSet)
router.register(r'municipality', views.MunicipalityViewSet)


urlpatterns = [
    re_path('', include(router.urls)),

]