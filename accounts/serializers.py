from django.db import IntegrityError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from lessons.serializers import CoursesSerializers

from .helpers import send_code
from .models import CustomUser


class RegisterSerializers(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password2 = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = CustomUser
        fields = ["username", "email", "balance", "password", "password2"]
        read_only_fields = ["balance"]

    def validate_email(self, value):
        if CustomUser.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account already uses this email.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password2": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        try:
            user = CustomUser.objects.create_user(is_active=False, **validated_data)
        except IntegrityError as error:
            raise serializers.ValidationError("This username or email is already registered.") from error

        try:
            send_code(user, "confirm")
        except OSError:
            user.delete()
            raise
        return user


class LoginSerializers(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class RefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        token = self.token_class(attrs["refresh"])
        try:
            JWTAuthentication().get_user(token)
        except AuthenticationFailed as error:
            raise TokenError("Session expired. Log in again.") from error

        return super().validate(attrs)


class LogoutSerializers(serializers.Serializer):
    refresh = serializers.CharField()


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ConfirmEmailSerializer(EmailSerializer):
    code = serializers.CharField(min_length=6, max_length=6, trim_whitespace=False)


class ResetPasswordSerializer(ConfirmEmailSerializer):
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class ProfileSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    balance = serializers.IntegerField()
    is_staff = serializers.BooleanField()
    created_courses = CoursesSerializers(many=True)
    purchased_courses = CoursesSerializers(many=True)
