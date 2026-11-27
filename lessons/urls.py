from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()

router.register(r'course', CourseDetailView, basename='course'),
router.register(r'category', CategoryDetailView, basename='category'),
router.register(r'resourse', ResoursesDetailView, basename='resourse'),


urlpatterns = [
    path('', include(router.urls)),
    path('list/', CourseListView.as_view(), name='list'),
]