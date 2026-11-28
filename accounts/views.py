from django.contrib.auth import authenticate
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from lessons.models import Courses

from .helpers import change_password, confirm_email, reset_password, send_account_code
from .serializers import (
    ChangePasswordSerializer, ConfirmEmailSerializer, EmailSerializer,
    LoginSerializers, LogoutSerializers,
    ProfileSerializer, RefreshSerializer, RegisterSerializers, ResetPasswordSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializers
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except OSError as error:
            return Response({"detail": str(error)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializers
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            return Response(
                {"detail": "Incorrect credentials or unconfirmed account."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "balance": user.balance,
        })


class RefreshView(TokenRefreshView):
    serializer_class = RefreshSerializer


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializers

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data["refresh"])
            if str(token.get("user_id")) != str(request.user.pk):
                return Response({"detail": "This token belongs to another user."}, status=status.HTTP_403_FORBIDDEN)
            token.blacklist()
        except TokenError:
            raise ValidationError({"refresh": "Invalid or expired refresh token."})
        return Response({"detail": "Logged out."})


class ConfirmEmailView(generics.GenericAPIView):
    serializer_class = ConfirmEmailSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if confirm_email(data["email"], data["code"]):
            return Response({"detail": "Email confirmed."})

        return Response({"code": "Invalid code."}, status=status.HTTP_400_BAD_REQUEST)


class SendCodeView(generics.GenericAPIView):
    serializer_class = EmailSerializer
    permission_classes = [AllowAny]
    purpose = "confirm"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            send_account_code(serializer.validated_data["email"], self.purpose)
        except OSError as error:
            return Response({"detail": str(error)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        return Response({"detail": "If the account is eligible, a code will be sent."})


class ForgotPasswordView(SendCodeView):
    purpose = "reset"


class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if reset_password(data["email"], data["code"], data["new_password"]):
            return Response({"detail": "Password reset."})

        return Response({"code": "Invalid code."}, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        change_password(request.user.pk, data["old_password"], data["new_password"])

        return Response({"detail": "Password changed. Log in again."})


class ProfileView(generics.GenericAPIView):
    serializer_class = ProfileSerializer

    def get(self, request):
        user = request.user
        profile = {
            "username": user.username,
            "email": user.email,
            "balance": user.balance,
            "is_staff": user.is_staff,
            "created_courses": Courses.objects.filter(author=user).order_by("id"),
            "purchased_courses": Courses.objects.filter(purchases__user=user).order_by("id"),
        }
        return Response(self.get_serializer(profile).data)
