from django.contrib.auth.models import AnonymousUser

from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions
from rest_framework import generics, viewsets, filters


class BaseModelSerializer(serializers.ModelSerializer):

    class Meta:
        abstract = True


class BaseViewSet(viewsets.ModelViewSet):
    permission_classes = (DjangoModelPermissions,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter,)
    search_fields = ['name']

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'list':
            permission_classes = (IsAuthenticated,)
        else:
            permission_classes = (DjangoModelPermissions,)

        return (permission() for permission in permission_classes)


class GenericCreate(generics.CreateAPIView):
    """
    This class save the owner of an object
    """

    def perform_create(self, serializer):
        if not isinstance(self.request.user, AnonymousUser) and self.request.user:
            serializer.save(owner_id=self.request.user.id)

        serializer.save()



