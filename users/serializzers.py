from django.core.checks.security.base import check_secret_key
from rest_framework import serializers
from rest_framework.generics import get_object_or_404
from sqlparse.engine.grouping import group

from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email',  'first_name', 'last_name', 'role', 'groups', 'date_joined')

        extra_kwargs = {
            'password': {'write_only': True},
            'role': {'required': False},
            'groups': {'required': False}
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get('request')

        if request and request.method in ['PUT', 'PATCH']:
            self.fields['password'].required = False

class AdminSerializer(UserSerializer):

    def create(self, validated_data):
        validated_data['role'] = 'Admin'
        return User.objects.create_user(**validated_data)

class TeacherSerializer(UserSerializer):


    def create(self, validated_data):
        validated_data['role'] = 'Teacher'
        return User.objects.create_user(**validated_data)


class StudentSerializer(UserSerializer):


    def create(self, validated_data):
        validated_data['role'] = 'Student'
        return User.objects.create_user(**validated_data)

