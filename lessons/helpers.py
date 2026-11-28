from django.db import DatabaseError
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError

from accounts.models import CustomUser

from .models import Courses, Purchase


def buy_course(user, course_id):
    course = get_object_or_404(
        Courses, pk=course_id, is_active=True, status=Courses.Status.ACCEPTED,
    )
    if Purchase.objects.filter(user=user, course=course).exists():
        raise ValidationError({"course": "You already bought this course."})

    buyer = CustomUser.objects.filter(pk=user.pk)
    updated = buyer.filter(balance__gte=course.price).update(balance=F("balance") - course.price)
    if not updated:
        raise ValidationError({"balance": "Insufficient balance."})

    try:
        Purchase.objects.create(user=user, course=course, paid_price=course.price)
    except DatabaseError:
        buyer.update(balance=F("balance") + course.price)
        raise

    balance = buyer.values_list("balance", flat=True).get()
    return {"course_id": course.pk, "paid_price": course.price, "balance": balance}
