from rest_framework.permissions import BasePermission


class IsAssessmentOwner(BasePermission):

    def has_object_permission(self, request, view, obj):

        return obj.assessment.trainer == request.user