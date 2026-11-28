from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BuyCourseView, CategoryDetailView, CourseDetailView, CourseListView,
    CourseVideoView, ModerateCourseView, ResoursesDetailView,
)

router = DefaultRouter()
router.register("course", CourseDetailView, basename="course")
router.register("category", CategoryDetailView, basename="category")
router.register("resourse", ResoursesDetailView, basename="resourse")

urlpatterns = [
    path("list/", CourseListView.as_view(), name="list"),
    path("course/<int:course_id>/buy/", BuyCourseView.as_view(), name="course-buy"),
    path("course/<int:course_id>/moderate/", ModerateCourseView.as_view(), name="course-moderate"),
    path("course/<int:course_id>/video/", CourseVideoView.as_view(), name="course-video"),
    path("", include(router.urls)),
]
