from rest_framework import serializers

from django.contrib.auth.models import Group, Permission
from django.contrib.auth.signals import user_logged_in

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.core.base.api.serializers import BaseModelSerializer
from apps.user.models import User

class UserSerializer(BaseModelSerializer):
    # ci = serializers.IntegerField()

    class Meta:
        model = User
        #fields = '__all__'
        fields = ['id', 'username', 'email', 'is_staff', 'first_name', 'last_name',  'is_superuser', 'is_enabled', 'groups', 'user_permissions']
        read_only_fields = ('id',)
        #exclude = ['password']


class PermissionSerializer(serializers.ModelSerializer):
    content_type = serializers.StringRelatedField()

    class Meta:
        model = Permission
        fields = '__all__'


class GroupSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True)

    class Meta:
        model = Group
        fields = ['id', 'name', 'permissions']


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Add custom claims
        token['name'] = user.first_name
        token['username'] = user.username
        token['is_enabled'] = user.is_enabled        
        token['rol'] = GroupSerializer(user.groups, many=True).data

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        refresh = self.get_token(self.user)

        data['refresh'] = str(refresh)
        data['access'] = str(refresh.access_token)

        
        # SIGNAL ADDED HERE
        user_logged_in.send(sender=self.user.__class__, request=self.context['request'], user=self.user)


        return data

