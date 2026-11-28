from rest_framework import serializers

from .models import Category, Courses, Resourses


class CourseListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Courses
        fields = ["id", "title", "description", "price", "category", "author", "created_at"]


class CoursesSerializers(serializers.ModelSerializer):
    is_active = serializers.BooleanField(default=True)

    class Meta:
        model = Courses
        fields = "__all__"
        read_only_fields = ["author", "status"]

    def validate_resourses(self, value):
        user = self.context["request"].user
        if value.author_id != user.pk and not user.is_staff:
            raise serializers.ValidationError("Choose a resource you own.")
        return value


class CategorySerializers(serializers.ModelSerializer):
    is_active = serializers.BooleanField(default=True)

    class Meta:
        model = Category
        fields = "__all__"


class ResoursesSerializers(serializers.ModelSerializer):
    is_active = serializers.BooleanField(default=True)
    video = serializers.FileField(write_only=True)

    class Meta:
        model = Resourses
        fields = "__all__"
        read_only_fields = ["author"]


class ModerationSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[Courses.Status.ACCEPTED, Courses.Status.REJECTED])


class PurchaseResponseSerializer(serializers.Serializer):
    course_id = serializers.IntegerField(read_only=True)
    paid_price = serializers.IntegerField(read_only=True)
    balance = serializers.IntegerField(read_only=True)
