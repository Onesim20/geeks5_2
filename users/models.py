from django.contrib.auth.models import User
from django.db import models
from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import (
    User,
    AbstractUser,
    AbstractBaseUser,
    PermissionsMixin,
)
from users.managers import CustomUserManager


class ConfirmCode(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='confirm_code')
    code = models.CharField(max_length=6)

    def __str__(self):
        return f'{self.user.username}: {self.code}'





class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    married = models.BooleanField(default=True)
    is_active = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=True)

    objects = CustomUserManager()

    REQUIRED_FIELDS = ["married"]
    USERNAME_FIELD = 'email'

    def __str__(self) -> str:
        return self.email or ""


class ConfirmationCode(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='confirmation_code')
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='confirmation_code')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Код подтверждения для {self.user.username}"
        return f"Код подтверждения для {self.user.email}"