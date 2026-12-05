from django.shortcuts import get_object_or_404

from rest_framework.generics import ListAPIView, CreateAPIView,RetrieveAPIView
from rest_framework import authentication,permissions
from rest_framework.exceptions import ValidationError

from submission_management.models import Submission
from submission_management.serializers import SubmissionSerializer

from assesment_management.models import Assesment

from submission_management.permissions import IsStudent, IsTutor


class SubmissionListView(ListAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SubmissionSerializer

    def get_queryset(self):

        if self.request.user.role == "student":

            return Submission.objects.filter(student=self.request.user)

        elif self.request.user.role == "tutor":

            return Submission.objects.filter(assessment__trainer=self.request.user)

       


class SubmissionCreateView(CreateAPIView):


    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = SubmissionSerializer

    def perform_create(self, serializer):

        assessment_id = self.kwargs.get("pk")

        assessment_obj = get_object_or_404(
            Assesment,
            id=assessment_id
        )

        if Submission.objects.filter(student=self.request.user,assessment=assessment_obj).exists():
            raise ValidationError({"message": "You have already submitted this assessment."})



        return serializer.save(
            student=self.request.user,
            assessment=assessment_obj
        )


class SubmissionRetrieveView(RetrieveAPIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = SubmissionSerializer

    def get_queryset(self):

        return Submission.objects.filter(
            student=self.request.user
        )