from rest_framework import serializers

from apps.core.api.generics.generic import BaseModelSerializer
from apps.core.models import Province, Municipality


class ProvinceSerializer(BaseModelSerializer):

    class Meta:
        model = Province
        fields = ('id', 'name', 'short_name', 'code', 'owner_id', 'create_date', 'update_date')
        read_only_fields = ('id', 'owner_id', 'create_date', 'update_date')


class MunicipalitySerializer(BaseModelSerializer):
    province = ProvinceSerializer(read_only=True)
    province_id = serializers.PrimaryKeyRelatedField(source='province', write_only=True, queryset=Province.objects.all())

    class Meta:
        model = Municipality
        fields = ('id', 'name', 'short_name', 'code', 'province', 'province_id', 'owner_id', 'create_date', 'update_date')
        read_only_fields = ('id', 'province', 'owner_id', 'create_date', 'update_date')


