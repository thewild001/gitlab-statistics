from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Group, Permission

from rest_framework.decorators import action
from rest_framework import filters
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from guardian.shortcuts import get_perms_for_model
from guardian.core import ObjectPermissionChecker
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_datatables.filters import DatatablesFilterBackend

from apps.core.base.api.views import BaseViewSet
from apps.user.api.serializers import serializer
from apps.user.models import User


class MyTokenObtainPairView(TokenObtainPairView):
    """
        Obtención del token para usar el API
    """
    serializer_class = serializer.MyTokenObtainPairSerializer


class UserViewSet(BaseViewSet):
    """
        User CRUD
    """
    queryset = User.objects.all()
    permission_classes = (IsAuthenticated, )
    serializer_class = serializer.UserSerializer
    search_fields = ['first_name', 'username']


class PermissionsViewSet(BaseViewSet):
    """
        CRUD permissions
    """
    queryset = Permission.objects.all()
    serializer_class = serializer.PermissionSerializer
    search_fields = ['name']

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'user_permissions']:
            permission_classes = (IsAuthenticated,)
        else:
            permission_classes = (IsAdminUser,)

        return (permission() for permission in permission_classes)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def user_permissions(self, request):
        """
            Listado de permisos que tiene el usuario autenticado
        """
        checker = ObjectPermissionChecker(request.user)
        structures = Structure.objects.all()
        checker.prefetch_perms(structures)
        group_perms = [perm.codename for perm in get_perms_for_model(Structure)]

        struct_perm = []
        for obj in structures:
            for perm in group_perms:
                # No additional lookups needed to check permissions
                if checker.has_perm(perm, obj):
                    struct_perm.append(('structure.' + perm + '-' + str(obj.id)))

        p = request.user.get_all_permissions().union(struct_perm)

        return Response({'permissions': p}, status=200)

    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser], url_path='structure', url_name='structure')
    def get_structure_permissions(self, request, *args, **kwargs):
        """
        Listado de permisos que solo aplican a la estructura
        """
        content_type = ContentType.objects.get_for_model(Structure)
        self.queryset = self.get_queryset().filter(content_type_id=content_type.id)

        return self.list(request, *args, **kwargs)


class GroupViewSet(BaseViewSet):
    """
        CRUD of Groups
    """
    queryset = Group.objects.all()
    serializer_class = serializer.GroupSerializer

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'list':
            permission_classes = (IsAuthenticated,)
        else:
            permission_classes = (IsAdminUser,)

        return (permission() for permission in permission_classes)

