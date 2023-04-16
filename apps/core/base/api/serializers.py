from rest_framework import serializers, status


class BaseModelSerializer(serializers.ModelSerializer):

    text = serializers.SerializerMethodField(method_name='get_text', read_only=True)

    class Meta:
        abstract = True
        read_only_fields = ('id', 'text')

    def get_text(self, obj):
        return str(obj)


class BaseListSerializer(serializers.Serializer):
    items = serializers.ListSerializer(child=serializers.CharField())
