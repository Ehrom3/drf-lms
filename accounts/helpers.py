from random import SystemRandom

from django.conf import settings
from django.core.mail import send_mail
from rest_framework.exceptions import ValidationError

from .models import CustomUser, EmailCode


def send_code(user, purpose):
    code = str(SystemRandom().randint(100000, 999999))
    try:
        sent = send_mail(
            "LMS verification code",
            f"Your LMS code for {purpose} is {code}.",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )
    except Exception as error:
        raise ValidationError("Could not send the email code.") from error

    if sent != 1:
        raise ValidationError("Could not send the email code.")

    EmailCode.objects.update_or_create(
        user=user,
        purpose=purpose,
        defaults={"code": code},
    )


def consume_code(user, purpose, code):
    deleted, _ = EmailCode.objects.filter(user=user, purpose=purpose, code=code).delete()
    return deleted > 0


def send_account_code(email, purpose):
    user = CustomUser.objects.filter(
        email__iexact=email,
        is_active=purpose == "reset",
    ).first()
    if user:
        send_code(user, purpose)


def confirm_email(email, code):
    user = CustomUser.objects.filter(email__iexact=email, is_active=False).first()
    if user and consume_code(user, "confirm", code):
        user.is_active = True
        user.save(update_fields=["is_active"])
        return True
    return False


def reset_password(email, code, new_password):
    user = CustomUser.objects.filter(email__iexact=email, is_active=True).first()
    if user and consume_code(user, "reset", code):
        save_password(user, new_password)
        return True
    return False


def change_password(user_id, old_password, new_password):
    user = CustomUser.objects.get(pk=user_id)
    if not user.check_password(old_password):
        raise ValidationError({"old_password": "Incorrect password."})
    save_password(user, new_password)
    EmailCode.objects.filter(user=user, purpose="reset").delete()


def save_password(user, password):
    user.set_password(password)
    user.save(update_fields=["password"])
