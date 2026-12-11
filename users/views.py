import secrets

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ConfirmCode
from .serializers import UserAuthSerializer, UserConfirmSerializer, UserRegisterSerializer


def generate_code():
    return f'{secrets.randbelow(1_000_000):06d}'


class RegistrationAPIView(APIView):
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                password=password,
                is_active=False
            )
            confirm_code = ConfirmCode.objects.create(user=user, code=generate_code())

        return Response(status=status.HTTP_201_CREATED,
                        data={'user_id': user.id, 'confirmation_code': confirm_code.code})


class ConfirmAPIView(APIView):
    def post(self, request):
        serializer = UserConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        with transaction.atomic():
            user.is_active = True
            user.save()
            ConfirmCode.objects.filter(user=user).delete()

        return Response(data={'message': 'User confirmed'})


class AuthorizationAPIView(APIView):
    def post(self, request):
        serializer = UserAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)

        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response(data={'key': token.key})

        pending = User.objects.filter(username=username, is_active=False,
                                      confirm_code__isnull=False).first()
        if pending and pending.check_password(password):
            return Response(status=status.HTTP_403_FORBIDDEN,
                            data={'detail': 'User is not confirmed'})

        return Response(status=status.HTTP_401_UNAUTHORIZED,
                        data={'detail': 'Invalid username or password'})