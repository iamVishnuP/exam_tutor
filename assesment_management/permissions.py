from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == "tutor"
        )

    def has_object_permission(self, request, view, obj):

        return obj.trainer == request.user