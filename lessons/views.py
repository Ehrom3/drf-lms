from django.shortcuts import render
from rest_framework import generics
from rest_framework.viewsets import ModelViewSet
from .models import Courses, Category, Resourses
from .serializers import CoursesSerializers, CategorySerializers, ResoursesSerializers
from rest_framework.permissions import AllowAny

class CourseListView(generics.ListAPIView):
    queryset = Courses.objects.get()
    serializer_class = CoursesSerializers
    permission_classes = [AllowAny]
    
class CourseDetailView(ModelViewSet):
    queryset = Courses.objects.get()
    serializer_class = CoursesSerializers
    
class CategoryDetailView(ModelViewSet):
    queryset = Category.objects.get()
    serializer_class = CategorySerializers

class ResoursesDetailView(ModelViewSet):
    queryset = Resourses.objects.get()
    serializer_class = ResoursesSerializers
    
    
    