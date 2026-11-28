from django.urls import path

from .views import (
    ChangePasswordView, ConfirmEmailView, ForgotPasswordView, LoginView,
    LogoutView, ProfileView, RefreshView, RegisterView, ResetPasswordView, SendCodeView,
)

urlpatterns = [
    path("reg/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("refresh/", RefreshView.as_view(), name="refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("confirm-email/", ConfirmEmailView.as_view(), name="confirm-email"),
    path("resend-code/", SendCodeView.as_view(), name="resend-code"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
    path("reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("profile/", ProfileView.as_view(), name="profile"),
]
