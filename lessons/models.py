from django.conf import settings
from django.db import models


class Resourses(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=350)
    video = models.FileField(upload_to="courses/")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Category(models.Model):
    title = models.CharField(max_length=245)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Courses(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    title = models.CharField(max_length=150)
    description = models.TextField(max_length=350)
    price = models.PositiveIntegerField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    resourses = models.ForeignKey(Resourses, on_delete=models.PROTECT)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)

    def __str__(self):
        return self.title


class Purchase(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Courses, related_name="purchases", on_delete=models.PROTECT)
    paid_price = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
