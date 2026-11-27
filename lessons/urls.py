from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()

router.register(r'mess', CourseDetailView, basename='course'),
router.register(r'menu', CategoryDetailView, basename='menu'),
router.register(r'complaint', ResoursesDetailView, basename='complaint'),


urlpatterns = [
    path('', include(router.urls)),
    path('list/', CourseListView.as_view(), name='list'),
]