from rest_framework import serializers
from .models import Courses, Category,Resourses

class CoursesSerializers(serializers.ModelSerializer):
    class Meta:
        model = Courses
        fields = '__all__'

class CategorySerializers(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
        
class ResoursesSerializers(serializers.ModelSerializer):
    class Meta:
        model = Resourses
        fields = '__all__'
        
