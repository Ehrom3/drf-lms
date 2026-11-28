from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    balance = models.PositiveIntegerField(default=100)
    info = models.CharField(max_length=255, blank=True)

    REQUIRED_FIELDS = ["email"]


class EmailCode(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    purpose = models.CharField(
        max_length=10,
        choices=[("confirm", "Confirm email"), ("reset", "Reset password")],
    )
    code = models.CharField(max_length=6)
