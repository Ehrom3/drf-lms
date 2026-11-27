from django.db import models
from django.contrib.auth.models import User

class Resourses(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=350)
    video = models.FileField()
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
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=350)
    price = models.IntegerField(blank=True, null=True)
    
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    resourses = models.ForeignKey(Resourses, on_delete=models.CASCADE)
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title

class LessonAccept(models.Model):
    STATUS = [
        ('PENDING','Ожидает ответа')
        ('REJECTED','Отказано')
        ('ACCEPTED','Успешно')
        ('NOT_ALLOWED','Временно не доступно')
    ]
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    courses = models.ForeignKey(Courses, on_delete=models.CASCADE)
    
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=123, choices=STATUS, default='PENDING')
    
    
