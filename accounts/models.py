from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    balance = models.PositiveIntegerField()
    info = models.CharField()

    def __str__(self):
        return self.user.username
