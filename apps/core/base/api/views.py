from django.contrib.auth.models import AnonymousUser
from django.db import transaction, IntegrityError

from rest_framework import serializers, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions
from rest_framework import generics, viewsets, filters
from rest_framework.response import Response

from django_filters import rest_framework as dj_filters

from apps.core.base.generics import BaseDjangoModelPermissions
from apps.core.base.api.serializers import BaseListSerializer


class BaseViewSet(viewsets.ModelViewSet):

    permission_classes = (BaseDjangoModelPermissions,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter, dj_filters.DjangoFilterBackend)
    search_fields = ['name']

    def get_serializer_class(self):

        if self.action == 'batch_delete':
            return BaseListSerializer

        return self.serializer_class

    @action(detail=False, methods=['post'])
    def batch_delete(self, request):
        """
            Delete a list of elements, rollback if fail
        """
        result = ()
        try:
            items = BaseListSerializer(data=request.data).initial_data
            with transaction.atomic():
                q = self.get_queryset().filter(id__in=items['items'])
                if not q:
                    return Response(status=status.HTTP_404_NOT_FOUND)

                result = q.delete()

        except (IntegrityError, Exception) as ex:
            return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(result, status=status.HTTP_204_NO_CONTENT)

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'list':
            permission_classes = (IsAuthenticated,)
        else:
            permission_classes = (BaseDjangoModelPermissions,)

        return (permission() for permission in permission_classes)


class GenericCreate(generics.CreateAPIView):
    """
    This class save the owner of an object
    """

    def perform_create(self, serializer):
        if not isinstance(self.request.user, AnonymousUser) and self.request.user:
            serializer.save(owner_id=self.request.user.id)

        serializer.save()
