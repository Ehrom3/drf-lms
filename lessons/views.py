from django.db.models.deletion import ProtectedError
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from .helpers import buy_course
from .models import Category, Courses, Purchase, Resourses
from .permissions import IsCourseAuthorOrAdmin
from .serializers import (
    CategorySerializers, CourseListSerializer, CoursesSerializers,
    ModerationSerializer, PurchaseResponseSerializer, ResoursesSerializers,
)


class CourseListView(generics.ListAPIView):
    queryset = Courses.objects.filter(status=Courses.Status.ACCEPTED, is_active=True).order_by("id")
    serializer_class = CourseListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category"]
    search_fields = ["title"]
    ordering_fields = ["price", "created_at", "title", "id"]


class CourseDetailView(ModelViewSet):
    queryset = Courses.objects.order_by("id")
    serializer_class = CoursesSerializers
    permission_classes = [IsAuthenticated, IsCourseAuthorOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.queryset.none()
        if user.is_staff:
            return self.queryset
        own_courses = self.queryset.filter(author=user)
        approved_courses = self.queryset.filter(status=Courses.Status.ACCEPTED, is_active=True)
        purchased_ids = Purchase.objects.filter(user=user).values_list("course_id", flat=True)
        purchased_courses = self.queryset.filter(pk__in=purchased_ids)
        return own_courses | approved_courses | purchased_courses

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        if self.request.user.is_staff:
            serializer.save()
        else:
            serializer.save(status=Courses.Status.PENDING)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError({"course": "A purchased course cannot be deleted."}) from error


class CategoryDetailView(ModelViewSet):
    queryset = Category.objects.order_by("id")
    serializer_class = CategorySerializers

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError({"category": "This category is used by a course."}) from error


class ResoursesDetailView(ModelViewSet):
    queryset = Resourses.objects.order_by("id")
    serializer_class = ResoursesSerializers

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.queryset.none()
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(author=user)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        resource = serializer.save()
        if not self.request.user.is_staff:
            Courses.objects.filter(resourses=resource).update(status=Courses.Status.PENDING)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError({"resource": "This resource is used by a course."}) from error


class ModerateCourseView(generics.GenericAPIView):
    serializer_class = ModerationSerializer
    permission_classes = [IsAdminUser]

    def patch(self, request, course_id):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        course = get_object_or_404(Courses, pk=course_id)
        course.status = serializer.validated_data["status"]
        course.save(update_fields=["status"])
        return Response(CoursesSerializers(course).data)


class BuyCourseView(generics.CreateAPIView):
    serializer_class = PurchaseResponseSerializer

    def create(self, request, course_id):
        purchase = buy_course(request.user, course_id)
        return Response(purchase, status=status.HTTP_201_CREATED)


class CourseVideoView(APIView):
    serializer_class = None

    def get(self, request, course_id):
        courses = Courses.objects.select_related("resourses")
        if not request.user.is_staff:
            own_courses = courses.filter(author=request.user)
            purchased_ids = Purchase.objects.filter(user=request.user).values_list("course_id", flat=True)
            purchased_courses = courses.filter(pk__in=purchased_ids)
            courses = own_courses | purchased_courses
        course = get_object_or_404(courses, pk=course_id)
        try:
            return FileResponse(
                course.resourses.video.open("rb"),
                as_attachment=True,
                content_type="application/octet-stream",
            )
        except FileNotFoundError as error:
            raise Http404 from error
