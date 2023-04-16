from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated



from apps.core.base.api.views import BaseViewSet
from apps.core.api.serializers import serializer
from apps.core.models import Province, Municipality


class ProvinceViewSet(BaseViewSet):
    """
        Province CRUD
    """
    queryset = Province.objects.all()
    serializer_class = serializer.ProvinceSerializer


class MunicipalityViewSet(BaseViewSet):
    """
        Municipality CRUD
    """
    queryset = Municipality.objects.all()
    serializer_class = serializer.MunicipalitySerializer
    filterset_fields = ('province', 'short_name')
    # filter_backends = (filters.DjangoFilterBackend,)
    # filterset_class = MunicipalityFilter


