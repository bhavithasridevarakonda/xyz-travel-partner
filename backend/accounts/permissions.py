from rest_framework.permissions import BasePermission


class IsVerifiedStudent(BasePermission):
    message = "Only verified students can use this app."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.is_verified
        )