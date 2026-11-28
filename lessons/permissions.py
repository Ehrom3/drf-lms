from rest_framework.permissions import BasePermission


class IsCourseAuthorOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in ["GET", "HEAD", "OPTIONS"]:
            return True
        if request.user.is_staff:
            return True
        return obj.author_id == request.user.pk
