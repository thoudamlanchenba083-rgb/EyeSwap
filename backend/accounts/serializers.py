from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import City, UserProfile


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'name', 'state']


class ProfileFields(serializers.Serializer):
    city = serializers.PrimaryKeyRelatedField(queryset=City.objects.all())
    phone = serializers.RegexField(r'^\+?[0-9]{10,14}$', required=False, allow_blank=True)
    lat = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-90, max_value=90, required=False, allow_null=True)
    lng = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-180, max_value=180, required=False, allow_null=True)


class RegisterSerializer(ProfileFields):
    username = serializers.CharField(max_length=150, validators=User._meta.get_field('username').validators)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('This username is taken.')
        return value

    def validate(self, data):
        validate_password(data['password'], User(username=data['username'], email=data['email']))
        return data

    @transaction.atomic
    def create(self, data):
        user = User.objects.create_user(data['username'], data['email'], data['password'])
        UserProfile.objects.create(user=user, city=data['city'], lat=data.get('lat'), lng=data.get('lng'))
        return user
