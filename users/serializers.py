from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import ConfirmCode


class UserAuthSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class UserRegisterSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150,
                                     validators=[UnicodeUsernameValidator()])
    password = serializers.CharField(max_length=128, trim_whitespace=False)

    def validate_username(self, username):
        if User.objects.filter(username=username).exists():
            raise ValidationError('User already exists!')
        return username

    def validate_password(self, password):
        try:
            password_validation.validate_password(password)
        except DjangoValidationError as error:
            raise ValidationError(list(error.messages))
        return password


class UserConfirmSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    code = serializers.CharField(min_length=6, max_length=6)

    def validate_code(self, code):
        if not (code.isascii() and code.isdigit()):
            raise ValidationError('Code must contain only digits!')
        return code

    def validate(self, attrs):
        try:
            user = User.objects.get(id=attrs['user_id'])
        except User.DoesNotExist:
            raise ValidationError({'user_id': 'User does not exist!'})
        if user.is_active:
            raise ValidationError({'user_id': 'User is already confirmed!'})
        try:
            confirm_code = user.confirm_code
        except ConfirmCode.DoesNotExist:
            raise ValidationError({'user_id': 'Confirmation code was not created for this user!'})
        if confirm_code.code != attrs['code']:
            raise ValidationError({'code': 'Invalid code!'})
        attrs['user'] = user
        return attrs