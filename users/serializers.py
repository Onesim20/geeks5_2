from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import ConfirmCode
from .models import ConfirmationCode
from .models import ConfirmationCode, CustomUser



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

class UserBaseSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField()





class RegisterValidateSerializer(UserBaseSerializer):
    def validate_username(self, username):
        try:
            User.objects.get(username=username)
            CustomUser.objects.get(username=username)
        except:
            return username
        raise ValidationError('User уже существует!')
    def validate_email(self, email):
        try:
            User.objects.get(email=email)
            CustomUser.objects.get(email=email)
        except:
            return email
        raise ValidationError('User уже существует!')

        code = attrs.get('code')

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            raise ValidationError('User не существует!')

        try:
            confirmation_code = ConfirmationCode.objects.get(user=user)
        except ConfirmationCode.DoesNotExist:
            raise ValidationError('Код подтверждения не найден!')

        if confirmation_code.code != code:
            raise ValidationError('Неверный код подтверждения!')