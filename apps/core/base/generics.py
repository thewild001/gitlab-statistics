from django.contrib.auth.models import AnonymousUser

from rest_framework import serializers
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions


class BaseDjangoModelPermissions(DjangoModelPermissions):

    perms_map = {
        'GET': [],
        'OPTIONS': [],
        'HEAD': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }



class BaseGenericCreate(generics.CreateAPIView):
    """
    This class save the owner of an object
    """

    def perform_create(self, serializer):
        if not isinstance(self.request.user, AnonymousUser) and self.request.user:
            serializer.save(owner_id=self.request.user.id)

        serializer.save()
