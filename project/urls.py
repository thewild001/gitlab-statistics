"""finder URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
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
from django.contrib import admin
from django.urls import path, include, re_path, reverse_lazy
from django.conf import settings
from django.contrib.staticfiles.urls import static, staticfiles_urlpatterns
from django.views.i18n import JavaScriptCatalog
from django.conf.urls.i18n import i18n_patterns
from django.utils.translation import gettext_lazy as _
#from django.views.decorators.cache import cache_page
from django.views.decorators.http import last_modified


from django.views.generic.base import RedirectView

from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView
)

#from . import settings
from apps.user.api import views as user_api_view
from apps.core import views as core_view

from rest_framework import permissions
# from drf_yasg2.views import get_schema_view
# from drf_yasg2 import openapi

# schema_view = get_schema_view(
#     openapi.Info(
#         title="API for Django Backend App",
#         default_version='v1',
#         description="Test description",
#         terms_of_service="https://www.google.com/policies/terms/",
#         contact=openapi.Contact(email="fortes@uci.cu"),
#         license=openapi.License(name="BSD License"),
#     ),
#     public=True,
#     permission_classes=(permissions.AllowAny,),
# )



urlpatterns = [
    

    # Admin backend
    path('', RedirectView.as_view(url=reverse_lazy('gitlab:gitlab_index'))),
    path('admin/', admin.site.urls),

    # JWT Authentication
    path('api/token/', user_api_view.MyTokenObtainPairView.as_view(), name='login_token'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),



    # apps urls
    # path('', include('apps.auditlog_manager.urls')),
    path('', include('apps.gitlab.urls', namespace='gitlab')),
    path('', include('apps.core.urls', namespace='core')),
    path('', include('apps.user.urls', namespace='user')),

    # user account management
    path('accounts/', include('django.contrib.auth.urls')),


    # API Documentation
    
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),


    # API Documentation: endregion


    #  SWAGGER 
    # re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    # path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    # path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),


    # SWAGGER: endregion


    # APIs urls
    path('api/permission/', include('apps.user.api.urls_permissions'), name='permission-api'),
    path('api/core/', include('apps.core.api.urls'), name='core-api'),
    path('api/user/', include('apps.user.api.urls'), name='user-api'),
    path('api/auditlog/', include('apps.auditlog_manager.api.urls'), name='auditlog-api'),

    # i18n urls
    path('i18n/', include('django.conf.urls.i18n')),
    # jsi18n default config
    path('jsi18n/', JavaScriptCatalog.as_view(), name='javascript-catalog'), 
    
]

# static files patterns
urlpatterns += staticfiles_urlpatterns()

# upload files patterns
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Prepend active LANGUAGE_CODE in apps urls
urlpatterns += i18n_patterns(
    
    path('', include('apps.core.urls')),
    path('', include('apps.user.urls')),
    
)



# Active toolbar if DEBUG is TRUE (y esta instalado: es dependencia de dev)
if settings.DEBUG:
    try:
        import debug_toolbar
    except ImportError:
        pass
    else:
        urlpatterns = [path('__debug__/', include(debug_toolbar.urls)), ] + urlpatterns
